require 'rexml/document'
require 'active_record'
require 'yaml'
require 'nokogiri'
require File.expand_path('/usr/src/redmine/config/environment',  __FILE__) # WICHTIG: Pfad anpassen für den regulären Gebrauch  '../config/environment'


module JiraMigration
  include REXML

  $correct_path ="/usr/src/redmine/"
  file = File.new($correct_path +'files/entities.xml') # WICHTIG: Pfad anpassen für den regulären Gebrauch  'entities.xml'
  $doc = REXML::Document.new file
  
  CONF_FILE = "map_jira_to_redmine.yml"

   # Tickets
  $ISSUE_REDMINE_ID ={}
  $ISSUE_HIERARCHY={}

   # Tracker
  $MIGRATED_ISSUE_TYPES = {}
  $MIGRATED_ISSUE_TYPES_BY_ID = {} 
  $MIGRATE_TRACKER_STATUS_PROJECT_KEY ={}
  $MIGRATED_TRACKER_PROJECT_BY_ID = {} 

  # Stati
  $MIGRATED_ISSUE_STATUS = {} 
  $MIGRATE_TRACKER_STATUS ={} # Wird für Workflow gebraucht
  $MIGRATED_ISSUE_STATUS_BY_ID = {}
  $MIGRATE_ISSUE_STATUS_CATEGORY ={} #speichert status categorie  ab 
  
  # Maps the Jira username to the Redmine Rails User object
  $MIGRATED_USERS_BY_USERNAME = {} 
  $USER_ALIAS ={}

  
  $MIGRATED_ISSUE_PRIORITIES = {}
  $MIGRATED_ISSUE_PRIORITIES_BY_ID = {}

  # Custom Fields
  $CUSTOM_FIELDS ={} 
  $CUSTOM_FIELD_OPTIONS ={}
  $CUSTOM_FIELD_VALUE ={}

  #Labels
  $LABEL ={}


  def self.log_error(message, log_file="usr/src/redmine/files/error_log.txt")
    begin
      File.open(log_file, "a") do |file|
        file.puts(message)
      end
    rescue IOError => e
      puts "Fehler beim Schreiben in die Log-Datei: #{e.message}"
    end
  end

  def self.get_all_options()
    # return all options 
    # Issue Type, Issue Status, Issue Priority
    ret = {}
    ret["types"] = self.get_jira_issue_types()
    ret["status"] = self.get_jira_status()
    ret["priorities"] = self.get_jira_priorities()

    return ret
  end

  def self.get_list_from_tag(xpath_query)
    # Get a tag node and get all attributes as a hash
    ret = []
    $doc.elements.each(xpath_query) {|node| ret.push(node.attributes.rehash)}

    return ret
  end

  class MyLabel
    attr_accessor :value, :jira_id, :redmine_id
  end
  
  class MyCustomField
    attr_accessor :name, :jira_id, :description,:format, :redmine_id
  end

  class MyCustomFieldOption
    attr_accessor :value, :jira_id, :jira_id_customfield,:sequence
  end

  class MyCustomFieldValue
    attr_accessor :issue, :jira_id, :jira_id_customfield,:stringvalue,:textvalue,:numbervalue,:datevalue
  end

  class MyIssueLink
    attr_accessor :jira_id, :jira_source,:jira_destination
  end

  class BaseJira 
    attr_reader :tag
    attr_accessor :new_record
    MAP = {}

    def map
      self.class::MAP
    end

    def initialize(node)
      @tag = node
    end

    def method_missing(key, *args, &block)


      if key.to_s.start_with?("jira_")
        attr = key.to_s.sub("jira_", "")
        res=  @tag.attributes[attr]
        return res
      end
      
      # puts "Method missing: #{key}"
      # puts "method_missing aufgerufen für: #{method_name}"
      puts "Aufrufpfad:"
      caller.each do |line|
        puts line
      end
      block.call if block_given?
      #raise NoMethodError key

    end

    def run_all_redmine_fields
      begin
        ret = {}
        self.methods.each do |method_name|
          m = method_name.to_s
          # pp("run_all_redmine_fields:::::", m) 
          if m.start_with?("red_")
            mm = m.to_s.sub("red_", "")
            ret[mm] = self.send(m)
          end
        end

        return ret
      rescue => e
        error_message =   "run_all_redmine_fields::::::::::" + e.to_s
        puts error_message
       #  JiraMigration.log_error(error_message)
      end
    end

    
    def migrate
           
      
      all_fields = self.run_all_redmine_fields()  
      record = self.retrieve
      # pp("migrate all_fields:::::::::", all_fields)
      # pp("migrate record::::::::::", record)
      if record
        record.update_attributes(all_fields)
      else
        record = self.class::DEST_MODEL.new all_fields
      end
     
      # correction Heribert
      record = self.correct_incompleteness(record)
      
      if self.respond_to?("before_save")
        self.before_save(record)
      end
      
     
      # correction Heribert
      begin
        record = self.save(record)
      rescue => e
        if e.to_s.include?("Assignee is invalid")
          begin
            record = correct_assignee(record) 
            record = self.save(record)             
          rescue => ee
            begin
              record = invalid_assignee(record) 
              record = self.save(record)               
            rescue => eee
              error_message =  "invalid_assignee:::::" + self.create_error_message(record) + "  " + eee.to_s
              # JiraMigration.log_error(error_message)
              puts  error_message
              
            end
          end
        else
          error_message = "migrate ERROR::::::::::"+ self.create_error_message(record) + "  " + e.to_s 
          # JiraMigration.log_error(error_message)
          puts  error_message
        end
      end
    

      memorize_issue_id(record)
      
      self.map[self.jira_id] = record
  
      self.new_record = record
      if self.respond_to?("post_migrate")
        self.post_migrate(record)
      end

      set_correct_date(record)

      return record 
      
    end

    def retrieve
      self.class::DEST_MODEL.find_by_name(self.jira_id)
    end
      

    def set_correct_date(record)
      return unless record.class.to_s == "Issue" && record.id.present?
    
      update_date = []
        
      if self.jira_created
        created_date = Time.parse(self.jira_created).strftime('%Y-%m-%d')
        update_date << "created_on = '#{created_date}'"
      end
    
      if self.jira_updated
        updated_date = Time.parse(self.jira_updated).strftime('%Y-%m-%d')
        update_date << "updated_on = '#{updated_date}'"
      end
    
      unless update_date.empty?
        sql = "UPDATE #{Issue.table_name} SET #{update_date.join(", ")} WHERE id = #{record.id}"
        ActiveRecord::Base.connection.execute(sql)
      end
    end
    


    def correct_incompleteness(record)
      case record.class.to_s
      when "Comment"
        # Behandlung für Kommentare
      when "Project"
        # Behandlung für Projekte
      when "Issue"

        begin
          unless record.priority_id
            ret[:priority_id] = 4
          end
        end

        # Autor korrigieren
        unless record.author_id
          migrated_user = $MIGRATED_USERS_BY_USERNAME[self.jira_creator] || $MIGRATED_USERS_BY_USERNAME[$USER_ALIAS[self.jira_creator]]
          record.author_id = migrated_user ? migrated_user.id : User.where(admin: true, status: 1).first.id
          unless migrated_user
            record.description = "#{record.description}\r\nUnknown author (author: #{self.jira_creator}).. Name was replaced during migration with #{User.where(admin: true, status: 1).first.login}"
          end
        end
    
        # Zuweiser korrigieren
        correct_assignee(record)
    
        # Mitglieder zum Projekt hinzufügen
        add_members_to_project(record) if record.project
    
        # Tracker zum Projekt hinzufügen, falls Projekt nicht nil
        add_tracker_to_project(record) if record.project
      when "Attachment"
        # Behandlung für Anhänge
        unless record.author_id
          migrated_user = $MIGRATED_USERS_BY_USERNAME[self.jira_creator] || $MIGRATED_USERS_BY_USERNAME[$USER_ALIAS[self.jira_creator]]
          record.author_id = migrated_user ? migrated_user.id : User.where(admin: true, status: 1).first.id
        end
      end
    
      record
    end

    def correct_assignee(record)
      tmp =$MIGRATED_USERS_BY_USERNAME[self.jira_assignee]
      
      if !tmp 
        tmp =$MIGRATED_USERS_BY_USERNAME[$USER_ALIAS[self.jira_assignee]]
      end

      if tmp 
        record.assigned_to_id=tmp.id
      else
        record.assigned_to_id=record.author_id
        begin
          if record.description
            record.description = record.description + "\r\n" + "Unknown assignee (assignee: #{self.jira_assignee}). Name was replaced during migration with author"
          else
            record.description =  "Unknown assignee (assignee: #{self.jira_assignee}). Name was replaced during migration with author"
          end
        rescue
          puts "ERROR :::::::: 1.1  No description"
        end
      end

      record
    end

    def invalid_assignee(record)
       
      record.assigned_to_id=record.author_id
      begin
        if  record.description
          record.description = record.description + "\r\n" + "Invalid assignee (assignee: #{self.jira_assignee}). Name was replaced during migration with author"
        else
          record.description = "Invalid assignee (assignee: #{self.jira_assignee}). Name was replaced during migration with author"
        end
      rescue
        puts "ERROR :::::::: 1.2  No description"
      end
      record
    end

    def add_tracker_to_project(record)
           
      if !record.project.tracker_ids.include?(record.tracker_id)
        tmp = Tracker.where(:id =>record.tracker_id)
        record.project.trackers << tmp
        record.project.tracker_ids << record.tracker_id
        record.project.save!
      
      end
    end

    def add_members_to_project(record)
      role = Role.where(position: 1).first
    
      if role.nil?
        puts 'Warning: No role with position 1 found. Creating "Anonymous" role..'
        role = Role.create(name: 'Anonymous', position: 1, permissions: [:view_issues])

        unless role.persisted?
          puts 'Error: Failed to create "Anonymous" role.'
          return
        end
      end
    
      add_member(record, record.author_id, role.id)
      add_member(record, record.assigned_to_id, role.id)
    end

    def add_member(record,user_id,role_id)
      member = Member.find_by_project_id_and_user_id(record.project_id, user_id)|| Member.new(:project_id => record.project_id, :user_id => user_id)
      member.user_id =user_id
      member.project_id = record.project_id
      member.role_ids =[role_id]
      member.save!

      if !record.project.members.include?(member)
        record.project.members << member
      end
     
    end

    def memorize_issue_id(record)
        $ISSUE_REDMINE_ID[self.jira_id]=record.id
    end

    def save(record)
      record.save!
      record.reload
    end
    

    def create_error_message(record)

      name=record.class.to_s 
      case name
      
      when "Project"
        name = name + " " + record.name + ": " + record.description
      when "User"
        begin
          name = name + " " + record.firstname + record.name + ": " + record.login
        rescue
          name = name +  ": " + record.login
        end   
      when "Issue"
        name = name + " " + record.subject + ": " + record.description  if  record.subject &&  record.description

      when "Attachment"
        name = name + " " + record.filename + ": " + record.description if  record.filename &&  record.description

      end

      return  name 
    end

  end

  class JiraProject < BaseJira
    DEST_MODEL = Project
    MAP = {}

    def retrieve
      self.class::DEST_MODEL.find_by_identifier(self.red_identifier)
    end

    def post_migrate(new_record)
      if !new_record.module_enabled?('issue_tracking')
        new_record.enabled_modules << EnabledModule.new(:name => 'issue_tracking')
      end
       
      list = read_tracker_list(new_record)
      unknown_list= prepare_unknown_list()
  
      if list
        
        $MIGRATED_ISSUE_TYPES.values.uniq.each do |issue_type|
          name = issue_type.name
        
          if list.include?(name)
            if !new_record.trackers.include?(issue_type)
              new_record.trackers << issue_type
            end
          end
        end
      else
        $MIGRATED_ISSUE_TYPES.values.uniq.each do |issue_type|        
          name = issue_type.name
          if unknown_list.include?(name)
            if !new_record.trackers.include?(issue_type)
              new_record.trackers << issue_type
            end
          end
        end
      end
    end

    def prepare_unknown_list
      list=[]
      if $MIGRATED_ISSUE_TYPES
        $MIGRATED_ISSUE_TYPES.each() do |key, value|
          if !$MIGRATED_TRACKER_PROJECT_BY_ID.find{|hash| hash==value}
            list.push value
          end
        end
      end
      
      if !list.include?("Bug")
        list << "Bug"
      end
      if !list.include?("Feature")
        list  << "Feature"
      end
      if !list.include?("Task")
        list << "Task"
      end

      return list
    end

    def read_tracker_list(new_record)
      list=[]
        key = new_record.identifier.to_s.upcase
        if key
          list = $MIGRATED_TRACKER_PROJECT_BY_ID[key]
        end
      
      return list
    end

    # here is the tranformation of Jira attributes in Redmine attribues
    def red_name
      self.jira_name
    end
    def red_description
      self.jira_description
    end
    def red_identifier
      ret = self.jira_key.downcase
      return ret
    end
  end

  class JiraUser < BaseJira
    DEST_MODEL = User
    MAP = {}
    def retrieve
      user = self.class::DEST_MODEL.find_by_login(self.red_login)
      if !user
        user = self.class::DEST_MODEL.find_by_mail(self.jira_emailAddress)
      end

      return user
    end
    def migrate
      super
     
      $MIGRATED_USERS_BY_USERNAME[self.jira_userName] = self.new_record
    end

    # First Name, Last Name, E-mail, Password
    # here is the tranformation of Jira attributes in Redmine attribues
    def red_firstname()
       # correction Heribert
      name1 =  self.jira_firstName
      if name1 && name1 !=""
        self.jira_firstName
      else
        self.jira_userName
      end
    end
    def red_lastname
       # correction Heribert
      name1 =  self.jira_lastName
      if name1 && name1 !=""
        self.jira_lastName
      else
        self.jira_lastName
      end
    end
    def red_mail
      self.jira_emailAddress
    end
    def red_password
      self.jira_userName
    end
    def red_login
      self.jira_userName
    end
   

    def before_save(new_record)
      new_record.login = red_login
    end
    #def red_username
    #  self.jira_name
    #end
  end

  class JiraAnonymousUser 

    attr_accessor :full_name,:email
    
    def add(username,full_name,email)
      if username.length >30 
        puts "The anonymous user #{username} cannot be taken into account because his username is longer than 30 characters."
        return nil
      end
    
     @username=username
     @full_name=full_name
     @email=email
     
      user = User.find_by_login(username)
      if !user
        user = User.create(:login =>username , :firstname  =>firstname,:lastname  =>lastname,:password  =>username,:mail  =>mail )
        user.save!
        user.reload
      end

      return user
     
    end

    def firstname()
      fn = @full_name.gsub(lastname, "")  if fn
      return fn.strip.capitalize  if fn

      @username
    end
    def lastname
      ln = @username[1..]  if ln
      return ln.strip.capitalize  if ln
      @username
    end

    def mail()
      
      return create_dummy_mail_address if  @email ==""
   
      user = User.find_by_mail(@email)
      
      return create_dummy_mail_address if user
      
      @email
    end

    private 

    def create_dummy_mail_address
      (User.count + 1).to_s + "@unknown.com"
    end
  end
  
  class JiraComment < BaseJira
    DEST_MODEL = Journal
    MAP = {}

    def initialize(node)
      super
      # get a body from a comment
      # comment can have the comment body as a attribute or as a child tag
      @jira_body = @tag.attributes["body"] || @tag.elements["body"].text
      
      if @jira_body  && @jira_body.include?("'")
        @jira_body = @jira_body.gsub("'"){|c| c="''"}
      end
    end

    def jira_marker
      return "FROM JIRA: #{self.jira_id}"
    end
    
    def migrate
      issue =JiraIssue::MAP[self.jira_issue]
      if issue
          user_id =nil
          if self.jira_userName
            tmp= $MIGRATED_USERS_BY_USERNAME[self.jira_userName]
            if tmp
                user_id = tmp.id
            end
          end
    
          if !user_id
            user_id = issue.author_id
          end
    
         
          begin
            sql = "INSERT INTO journals
            (journalized_id, journalized_type, user_id, notes, created_on, private_notes)
            VALUES(#{issue.id}, 'Issue', #{user_id}, '#{@jira_body}', '#{DateTime.parse(self.jira_created).strftime('%Y-%m-%d')}', false);"
     
            ActiveRecord::Base.connection.execute(sql)
          rescue  => e
            error_message =  "Journals::::::: " + e.to_s
          end
         
      end
    end
    # here is the tranformation of Jira attributes in Redmine attribues
    def red_notes
      self.jira_marker + "\n" + @jira_body
    end
    def red_created_on
      DateTime.parse(self.jira_created)
    end
    def red_user
      # retrieving the Rails object
    end
    def red_journalizedIssue
      $MIGRATED_USERS_BY_USERNAME[self.jira_userName]
      # retrieving the Rails object
      JiraIssue::MAP[self.jira_issue]
    end

  end

  class JiraIssue < BaseJira
    DEST_MODEL = Issue
    MAP = {}
    # attr_reader :jira_id, :jira_key, :jira_project, :jira_reporter, 
    #            :jira_type, :jira_summary, :jira_assignee, :jira_priority,
    #            :jira_resolution, :jira_status, :jira_created, :jira_resolutiondate
    attr_reader  :jira_description, :jira_reporter, :jira_assignee,:jira_created, :jira_key, :jira_creator, :jira_duedate, :jira_timeestimate, :jira_summary

    def initialize(node)
      super
     
      @tag = node
      @jira_key = node.attributes.get_attribute("key").value if node.attributes.get_attribute("key")
      
      @jira_created = node.attributes.get_attribute("created").value if   node.attributes.get_attribute("created")
      @jira_duedate = node.attributes.get_attribute("duedate").value if   node.attributes.get_attribute("duedate")
      @jira_timeestimate = node.attributes.get_attribute("timeestimate").value if   node.attributes.get_attribute("timeestimate")
      @jira_creator = node.attributes.get_attribute("creator").value if  node.attributes.get_attribute("creator")
      @jira_reporter = node.attributes.get_attribute("reporter").value if node.attributes.get_attribute("reporter")
      @jira_assignee = node.attributes.get_attribute("assignee").value if node.attributes.get_attribute("assignee")
      @jira_description = node.attributes.get_attribute("description").value if node.attributes.get_attribute("description") 
      @jira_summary = node.attributes.get_attribute("summary").value if node.attributes.get_attribute("summary") 

    end

    def add_description(desc)
      @jira_description = +"\n" + desc
    end

    def jira_marker
      return "FROM JIRA: #{self.jira_key}\n"
    end
   
    def retrieve
    # correction Heribert 
    rescue
      Issue.first.each(:conditions => "description LIKE '#{self.jira_marker}%'")
    end

    def red_project
      # needs to return the Rails Project object
      proj = self.jira_project
      JiraProject::MAP[proj]
    end
    
    def red_subject
      #:subject => encode(issue.title[0, limit_for(Issue, 'subject')]),
      self.jira_summary
    end

    def red_description
      dsc = self.jira_marker + "\n"
      begin
        dsc += "Label:" + $Label[self.jira_id].to_s + "\n"
        pp("Label on ::::::::",  $Label[self.jira_id].to_s)
      rescue
        pp("No Label on ::::::::", self.jira_id)
        labels.each {|l| pp( l) }
      end
      if @jira_description
       
        dsc += @jira_description 
      else
        dsc += self.red_subject
      end
      return dsc
    end

    def red_priority
      name = $MIGRATED_ISSUE_PRIORITIES_BY_ID[self.jira_priority]
      $MIGRATED_ISSUE_PRIORITIES[name]
    end
    def red_created_on
      if self.jira_created
        Time.parse(self.jira_created)
      end
    end

    def red_start_date
      if self.jira_created
        Time.parse(self.jira_created)
      end
    end

    def red_due_date
      if self.jira_duedate
        Time.parse(self.jira_duedate)
      end
    end

    def red_estimated_hours
      # Annahme: jira_timeestimate sind Minuten
      if self.jira_timeestimate
        self.jira_timeestimate.to_i / 3600
      end
    end

    def red_updated_on
      Time.parse(self.jira_updated)
    end
    def red_status
      name = $MIGRATED_ISSUE_STATUS_BY_ID[self.jira_status]
      $MIGRATED_ISSUE_STATUS[name]
    end
    def red_tracker
      type_name = $MIGRATED_ISSUE_TYPES_BY_ID[self.jira_type]
      $MIGRATED_ISSUE_TYPES[type_name]

    end
    def red_author
      $MIGRATED_USERS_BY_USERNAME[self.jira_author] if $MIGRATED_USERS_BY_USERNAME.has_key?(self.jira_author)    
    end
    def red_assigned_to
      $MIGRATED_USERS_BY_USERNAME[self.jira_assignee] if $MIGRATED_USERS_BY_USERNAME.has_key?(self.jira_assignee)
    end

  end

  class JiraAttachment < BaseJira
    DEST_MODEL = Attachment
    MAP = {}

    def retrieve
      self.class::DEST_MODEL.find_by_disk_filename(self.red_filename)
    end
    def before_save(new_record)
      new_record.container = self.red_container
    end

    # here is the tranformation of Jira attributes in Redmine attribues
    #<FileAttachment id="10084" issue="10255" mimetype="image/jpeg" filename="Landing_Template.jpg" 
    #                created="2011-05-05 15:54:59.411" filesize="236515" author="emiliano"/>
    def red_filename
      self.jira_filename.gsub(/[^\w\.\-]/,'_')  # stole from Redmine: app/model/attachment (methods sanitize_filenanme)
    end
    def red_disk_filename 
      Attachment.disk_filename(self.jira_issue+self.jira_filename)
    end
    def red_content_type 
      self.jira_mimetype.to_s.chomp
    end
    def red_filesize 
      self.jira_filesize
    end
    def red_created_on
      DateTime.parse(self.jira_created)
    end
    def red_author
      return $MIGRATED_USERS_BY_USERNAME[self.jira_author] if $MIGRATED_USERS_BY_USERNAME.has_key?(self.jira_author)
     
      User.where(login: "admin").first
    end
    def red_container
      JiraIssue::MAP[self.jira_issue]
    end
  end

  class StatusRelation
    
    def initialize
      $MIGRATE_TRACKER_STATUS.each do |key,value|
        migrate_status(key,value)
      end
    end

    def migrate_status(workflow_name,status_names)

      role_list = Role.select('id').all.where.not(position: 0)
      role_list =role_list.as_json
      
      project = current_project(workflow_name)
    
      if project
        project.trackers.each do |tracker|
          
          if tracker
            default_status =nil
            if status_names
              status_count = 0
              status_names.each do |status_name|
                status = current_status status_name
               
                if status       
                  status_count+=1
                  if status_count ==1
                    default_status =status
                  end
                  if status_count ==status_names.count
                    status.is_closed = true
                  end
              
                  role_list.each do |role_id|
                    workflow = WorkflowTransition.create!(:role_id => role_id['id'], :tracker_id => tracker.id, :old_status_id => status.id, :new_status_id => status.id)    
                    save workflow
                    migrate_status_transition(tracker.id,status_names,status_name, status.id,role_id['id'])
                  end

                  if default_status
                    tracker.default_status = default_status
                    save tracker
                  end
                end
              end
            end
          end
        end
      end     
    end

    def migrate_status_transition(tracker_id,status_names, old_status_name, status_id, role_id)
      status_names.each do |status_name|
        if  old_status_name != status_name
          status = current_status status_name
          if status
            workflow = WorkflowTransition.create!(:role_id =>role_id, :tracker_id => tracker_id, :old_status_id => status_id, :new_status_id => status.id)    
            save workflow
          end 
        end
      end
    end
   
    def save(record)
      record.save!
      record.reload
      return record
    end

    def current_status(name)
      IssueStatus.find_by(name:name)
    end
   
    def current_project(workflow_name)
      identifier= $MIGRATE_TRACKER_STATUS_PROJECT_KEY[workflow_name]
      if identifier
        return Project.find_by(identifier:identifier.downcase)
      end
      return nil
    end

  end

  class JiraCustomField 


    $multy_name={}

    def migrate(my_custom_field, identifier,issue_id, value)

      n =  check_name(my_custom_field.name[0,29])
      d= my_custom_field.description
      f= my_custom_field.format
     
      field = IssueCustomField.new(:name => n, :field_format => f,  :description => d)
     
     
      if f=="list"
        id= my_custom_field.jira_id
        field.possible_values = put_list(id)
      end
      
      project= current_project(identifier)
      project.issue_custom_fields << field

      save(project)
      
      project.trackers.each do |tracker|
        field.trackers<<tracker    
      end
      
      save(field)

      migrate_value(field.id, issue_id, value)
            
      field.id
    end

    def migrate_value(field_id, issue_id, value)
      
      if issue_id.present?
        v = CustomValue.new :custom_field_id => field_id, :value => value, :customized_id => issue_id, :customized_type => 'Issue'
        if v.save
         
          puts "CustomValue gespeichert für Issue ID: #{issue_id}"
        else
          error_message =  "migrate ERROR:::::::::: Fehler beim Speichern von CustomValue für Issue ID: #{issue_id} - Fehler: #{v.errors.full_messages.join(", ")}"
          # JiraMigration.log_error(error_message)
          puts error_message
         
        end
      else
      
        error_message =   "migrate ERROR:::::::::: Warnung: CustomValue nicht gespeichert, da keine gültige issue_id vorhanden ist."
        # JiraMigration.log_error(error_message)
        puts error_message
      end
    end
    
    def put_list(id)
      result=""
      select=[]

 
      $CUSTOM_FIELD_OPTIONS.each_value do |value|
        if value.jira_id_customfield==id
          select << value
        end
      end
       
    
      if select  && select.count>0
        select.sort_by {|value| value.sequence}
        select.each do | item|
          result  += item.value.to_s + "\n"
        end
      end
      return result
    end
   
    def save(record)
      record.save!
      record.reload
      return record
    end

    def check_name(name)
      number=0
      k = name
      if $multy_name.key?(k)
        res= $multy_name[k]
        number= res+1
        l = number.to_s.length
        l = 29 - (l + 2)
        name =name[0, l]
        name = name + "(#{number})"
      end
      $multy_name[k]=number
      return name
    end
    
    def current_project(identifier)
      Project.find_by(identifier:identifier)
    end

    def current_default_status(id)
      IssueStatus.find_by(id: id)
    end
    
  end
  
  def self.parse_projects()
    # $doc.elements.each('/entity-engine-xml/Action') do |n|
    # pp("self.parse_projects", n)
    # end
    # PROJECTS:
    # for project we need (identifies, name and description)
    # in exported data we have name and key, in Redmine name and descr. will be equal
    # the key will be the identifier
    projs = []
    $doc.elements.each('/*/Project') do |node|
      proj = JiraProject.new(node)
      projs << proj
    end

    migrated_projects = {}
    projs.each do |p|
      #puts "Name and descr.: #{p.red_name} and #{p.red_description}"
      #puts "identifier: #{p.red_identifier}"
      migrated_projects[p.jira_id] = p
    end
    #puts migrated_projects
    return projs
  end

  def self.parse_users()
    users = []
    #users = self.get_list_from_tag('/*/OSUser')
    # For users in Redmine we need:
    # First Name, Last Name, E-mail, Password
    # In Jira, the fullname and email are property (a little more hard to get)

    $doc.elements.each('/entity-engine-xml/User') do |node|
      user = JiraUser.new(node)
      users.push user
    end

    return users
  end

  def self.parse_anonymous_users()
    log_ids=[]
    $doc.elements.each("entity-engine-xml/AuditChangedValue[@name='Username']") do |node|
      delta_to = node.attributes.get_attribute("deltaTo").value if   node.attributes.get_attribute("deltaTo")
        if  !$MIGRATED_USERS_BY_USERNAME[delta_to]
          log_id = node.attributes.get_attribute("logId").value if   node.attributes.get_attribute("logId")
          if log_id
            log_ids.push(log_id) 
          end
        end
    end
    log_ids
  end

  def self.create_users_by_logIds(logIds)
     
    anonymous= JiraAnonymousUser.new
    logIds.each() do |log_id|
        
      full_name=""
      user_name=""
      email=""
      
      $doc.elements.each("entity-engine-xml/AuditChangedValue[@logId=#{log_id}]")do |node| 
        
        full_name = node.attributes.get_attribute("deltaTo").value if node.attributes["name"]=="Full name" 
        user_name = node.attributes.get_attribute("deltaTo").value if  node.attributes["name"]=="Username" 
        email = node.attributes.get_attribute("deltaTo").value if   node.attributes["name"]=="Email" 
      end

      user=anonymous.add(user_name,full_name,email)
     
      $MIGRATED_USERS_BY_USERNAME[user_name] = user if user
    end

  end

  def self.create_alias
    $doc.elements.each("entity-engine-xml/AuditItem[@objectType='USER']")do |node|
        
      objectId = node.attributes.get_attribute("objectId").value if node.attributes["objectId"]
      objectName = node.attributes.get_attribute("objectName").value if  node.attributes["objectName"]
        
      
        if objectId && objectName && objectId != objectName
          if $USER_ALIAS[objectId] == nil
            $USER_ALIAS[objectId] = objectName
          end
        end
    end
  end

  ISSUE_TYPE_MARKER = "(choose a Redmine Tracker)"
  DEFAULT_ISSUE_TYPE_MAP = {
    # Default map from Jira (key) to Redmine (value)
    # the comments on right side are Jira definitions - http://confluence.atlassian.com/display/JIRA/What+is+an+Issue#
    "Bug" => "Bug",              # A problem which impairs or prevents the functions of the product.
    "Improvement" => "Feature",  # An enhancement to an existing feature.
    "New Feature" => "Feature",  # A new feature of the product.
    "Task" => "Task",            # A task that needs to be done.
    "Custom Issue" => "Support", # A custom issue type, as defined by your organisation if required.
  }

  def self.get_jira_issue_types()
    # Issue Type
    issue_types = self.get_list_from_tag('/*/IssueType') 
    #migrated_issue_types = {"jira_type" => "redmine tracker"}
   
    migrated_issue_types = {}
    issue_types.each do |issue|
      migrated_issue_types[issue["name"]] = DEFAULT_ISSUE_TYPE_MAP.fetch(issue["name"], ISSUE_TYPE_MARKER)
      $MIGRATED_ISSUE_TYPES_BY_ID[issue["id"]] = issue["name"]
    end

    return migrated_issue_types 
  end

 
  ISSUE_STATUS_MARKER = "(choose a Redmine Issue Status)"
  DEFAULT_ISSUE_STATUS_MAP = {
    # Default map from Jira (key) to Redmine (value)
    # the comments on right side are Jira definitions - http://confluence.atlassian.com/display/JIRA/What+is+an+Issue#
    "Open" => "New",                # This issue is in the initial 'Open' state, ready for the assignee to start work on it.
    "In Progress" => "In Progress", # This issue is being actively worked on at the moment by the assignee.
    "Resolved" => "Resolved",       # A Resolution has been identified or implemented, and this issue is awaiting verification by the reporter. From here, issues are either 'Reopened' or are 'Closed'.
    "Reopened" => "Assigned",       # This issue was once 'Resolved' or 'Closed', but is now being re-examined. (For example, an issue with a Resolution of 'Cannot Reproduce' is Reopened when more information becomes available and the issue becomes reproducible). From here, issues are either marked In Progress, Resolved or Closed.
    "Closed" => "Closed",           # This issue is complete. ## Be careful to choose one which a "issue closed" attribute marked :-)
  }

  def self.get_jira_status()
    # Issue Status
    issue_status = self.get_list_from_tag('/*/Status') 
    migrated_issue_status = {}
    issue_status.each do |issue|
      migrated_issue_status[issue["name"]] = DEFAULT_ISSUE_STATUS_MAP.fetch(issue["name"], ISSUE_STATUS_MARKER)
      $MIGRATED_ISSUE_STATUS_BY_ID[issue["id"]] = issue["name"]
      $MIGRATE_ISSUE_STATUS_CATEGORY[issue["name"]]= issue["statuscategory"]
    end
    return migrated_issue_status
  end

  ISSUE_PRIORITY_MARKER = "(choose a Redmine Enumeration Issue Priority)"
  DEFAULT_ISSUE_PRIORITY_MAP = {
    # Default map from Jira (key) to Redmine (value)
    # the comments on right side are Jira definitions - http://confluence.atlassian.com/display/JIRA/What+is+an+Issue#
     "Blocker" => "Immediate", # Highest priority. Indicates that this issue takes precedence over all others.
     "Critical" => "Urgent",   # Indicates that this issue is causing a problem and requires urgent attention.
     "Major" => "High",        # Indicates that this issue has a significant impact.
     "Minor" => "Normal",      # Indicates that this issue has a relatively minor impact.
     "Trivial" => "Low",       # Lowest priority.
  }

  def self.get_jira_priorities()
    # Issue Priority
    issue_priority = self.get_list_from_tag('/*/Priority') 
    migrated_issue_priority = {}
    issue_priority.each do |issue|
      migrated_issue_priority[issue["name"]] = DEFAULT_ISSUE_PRIORITY_MAP.fetch(issue["name"], ISSUE_PRIORITY_MARKER)
      $MIGRATED_ISSUE_PRIORITIES_BY_ID[issue["id"]] = issue["name"]
    end
    return migrated_issue_priority
  end

  def self.resolve_redmine_priority_id(priority_name)
    priority = IssuePriority.find_by(name: priority_name)
    priority ? priority.id : nil
  end

  def self.parse_comments()
    ret = []
   
    $doc.elements.each('/*/Action[@type="comment"]') do |node|
      comment = JiraComment.new(node)
      ret.push(comment)
    end
    return ret
  end 
  
  def self.parse_issues()
    ret = []
    $doc.elements.each('/*/Issue') do |node|
      
      issue = JiraIssue.new(node)
      desc= $doc.elements["/*/Issue[@key='#{issue.jira_key}']/description"]
      desc= desc.to_s.gsub("<description><![CDATA[","").gsub("]]></description>","") if desc
   
      issue.add_description(desc)  if desc

      ret.push(issue)
    end
    return ret
  end 

  def self.parse_attachments()
    attachs = []    
    $doc.elements.each('/*/FileAttachment') do |node|
      attach = JiraAttachment.new(node)
      attachs.push(attach)
    end

    return attachs
  end

  def self.parse_tracker_relation()
    #read all Projects
    proj_key=""
    list_name=[]

    migrate_tracker_by_id={}
    $doc.elements.each('/*/Project') do |proj|
      list_name=[]
      list_scheme=[]
      list_issuetype=[]

      id= proj["id"].to_s
      proj_key= proj["key"].to_s
      #read all Issues
      $doc.elements.each("/*/Issue[@project='#{id}']") do |issue|
        type = issue["type"].to_s

        if !list_issuetype.include?(type)
          list_issuetype << type

          workflowShemeEntity=$doc.elements["/*/IssueTypeScreenSchemeEntity[@issuetype='#{type}']"]
          if workflowShemeEntity
            scheme_id= workflowShemeEntity["scheme"].to_s
                      
            if !list_scheme.include?(scheme_id)
              list_scheme << scheme_id
              #read corresponded scheme
              $doc.elements.each("/*/WorkflowSchemeEntity[@scheme='#{scheme_id}']") do |scheme|
                if scheme
                  type1 = scheme["issuetype"].to_s
                  #read corresponded IssueType
                  name_item=$doc.elements["/*/IssueType[@id='#{type1}']"]
                  result= read_name(list_name,name_item) 
                  list_name= result[0]     
                end
              end
            end
          end
        end
        if !(list_name && list_name.count>0)
          name_item=$doc.elements["/*/IssueType[@id='#{type}']"]
          result= read_name(list_name,name_item) 
          list_name= result[0] 
        end
      end
      migrate_tracker_by_id[proj_key]=list_name
    end
    return migrate_tracker_by_id
  end

  def self.set_status_relation
    StatusRelation.new
  end

  def self.parse_tracker_default_status(jira_name)

    issuetype=$doc.elements["/*/IssueType[@name='#{jira_name}']"]
    issuetype_id = issuetype["id"]  if issuetype
    workflow_scheme_entity=$doc.elements["/*/WorkflowSchemeEntity[@issuetype='#{issuetype_id}']"]
    workflow = workflow_scheme_entity["workflow"] if workflow_scheme_entity
    stati_names= $MIGRATE_TRACKER_STATUS[workflow]
    
    if stati_names && stati_names.length>0
      s= IssueStatus.where(name: stati_names).first
      return s.id if s 
    end

    #default => New
    1
  end

  def self.parse_tracker_relation_status
    migrate_tracker_status={}
    $doc.elements.each("/*/Workflow") do |workflow|
      workflow_name = workflow["name"].to_s
      result=parse_step(workflow.to_s)
      if result && result.count>0
        migrate_tracker_status[workflow_name]=result
      end
    end
    return migrate_tracker_status 
  end

  def self.parse_tracker_relation_status_key
    migrate_tracker_status={}
    $MIGRATE_TRACKER_STATUS.each do |key, value|
      $doc.elements.each("/*/WorkflowSchemeEntity[@workflow='#{key}']") do |workflow|
        issuetype = workflow["issuetype"]
        if issuetype && issuetype.to_i > 0
          $doc.elements.each("/*/Issue[@type='#{issuetype}']") do |issue|
            if issue
              project_id =   issue["project"]

              if project_id
                project=$doc.elements["/*/Project[@id='#{project_id}']"]
                if project
                  migrate_tracker_status[key]= project["key"]
                end
              end
            end
          end
        end
      end    
    end
   migrate_tracker_status
  end

  def self.read_workflow_steps(workflow)
    workflowItem = $doc.elements["/*/Workflow[@name='#{workflow}']"]
    if workflowItem
      n = workflowItem.to_s
      result= parse_step(n)
      return result
    end 
  end

  def self.read_name(list,name_item)
    name=""
    if name_item
      name= name_item["name"].to_s
      if !list.include?(name)
        list << name
      end
    end
    return [list, name]
  end

  def self.parse_step(value)
   
    names=[]
    if value.include?("<steps>")
      st =value.index("<steps>")
      en =value.index("</steps>")
      tmp = value[st+7,en]
      start =0
      count_loop=0

      loop do
        count_loop+=1
        result = split_step(tmp,start)
        if !result
          break
        end
        n =parse_name(result[0])
        if !names.include?(n)
          names << n
        end

        old_start = start
        start = result[1]
        if !start || old_start> start
          pp("start || old_start> start", count_loop, old_start, start,names)
          break
        end
        start+=1
      end
    
    end
    return names
  end

  def self.split_step(value, start)
    if start < value.length 
      tmp = value[start..-1]
      if tmp
        st =tmp.index("<step")
        en =tmp.index("</step")
        if st && en
          return [tmp[st,en-st],start + st + (en-st)]
        end
      end
    end
    return nil
  end

  def self.parse_name(value)
    st =value.index("name=")
    result=""
    if st
      st+=5
      tmp1 =value[st..]
      
      en =tmp1.index(">\n")
      if en    
        result= tmp1[0,en]
      else
        result= tmp1
      end
    end
    if result
      result.delete!("\"")
    end
    return result
  end

  def self.search_project_abbreviation(workflow_name)

    if workflow_name
      $doc.elements.each("/*/WorkflowSchemeEntity[@workflow='#{workflow_name}']") do |workflowschemeentity|
        issuetype= workflowschemeentity["issuetype"]
        if issuetype
          i = issuetype.to_i
          if i >0
            issue=$doc.elements["/*/Issue[@type='#{issuetype}']"]
            if issue
              project_id = issue["project"]
              if project_id
                project=$doc.elements["/*/Project[@id='#{project_id}']"]
                if project
                  return project["key"]
                end
              end
            end
          end
        end
      end
    end
  end

  def self.parse_label
    result={}
    $doc.elements.each("/*/Label") do |label|
      if label
        id = label["issue"]
        result[id]=label["label"]
      end
    end
    return result
  end

  def self.parse_custom_fields
    result={}
    $doc.elements.each("/*/CustomField") do |custom_field|
      if custom_field
        id = custom_field["id"]
        cf = MyCustomField.new
        cf.name = custom_field["name"]
        cf.jira_id  = custom_field["id"]
        cf.format = format_custom_field(custom_field["customfieldtypekey"].to_s)
        cf.description = custom_field["description"]
        result[id]=cf
      end
    end
    return result
  end

  def self.parse_custom_field_options
    result={}
    $doc.elements.each("/*/CustomFieldOption") do |custom_field|
      if custom_field
        id = custom_field["id"]
        cf = MyCustomFieldOption.new
        cf.value = custom_field["value"]
        cf.jira_id = custom_field["id"]
        cf.jira_id_customfield = custom_field["customfield"]
        cf.sequence = custom_field["sequence"]
        result[id]=cf
      end
    end
    return result
  end

  def self.parse_custom_values
    result={}
    $doc.elements.each("/*/CustomFieldValue") do |custom_field_value|
      if custom_field_value
        id = custom_field_value["id"]
        cfv = MyCustomFieldValue.new
        cfv.issue  = custom_field_value["issue"]
        cfv.jira_id  = custom_field_value["id"]
        cfv.jira_id_customfield  = custom_field_value["customfield"]
        
        if custom_field_value["stringvalue"]
          cfv.stringvalue = custom_field_value["stringvalue"]
        elsif custom_field_value["textvalue"]
          cfv.textvalue = custom_field_value["textvalue"]
        elsif custom_field_value["numbervalue"]
          cfv.numbervalue = custom_field_value["numbervalue"]
        elsif custom_field_value["datevalue"]
          cfv.datevalue = custom_field_value["datevalue"]
        elsif custom_field_value["listvalue"] 
          cfv.stringvalue = custom_field_value["listvalue"]
        
        end

        result[id]=cfv
      end
    end
    return result
  end

  def self.format_custom_field(format)
    if format.include?(":textfield")
      return "string"
    elsif format.include?(":textarea")
      return "text"
    elsif format.include?(":float")
      return "int"
    elsif format.include?(":datepicker")
      return "date"
    elsif format.include?(":select")
      return "list"
    else
      return "string"
    end
    
  end

  def self.search_project_from_issue(issue_id)
    issue = $doc.elements["/*/Issue[@id='#{issue_id}']"]

    if issue
      project_id = issue["project"]

      if project_id
        project = $doc.elements["/*/Project[@id='#{project_id}']"]
        if project
            name= project["name"]
            key= project["key"]

            return [project_id,name,key]
        end
      end
    end
  end
  
  def self.migrate_custom_fields()
    customfield_list=[]
    fields_ids={}

    $CUSTOM_FIELD_VALUE.each do |key, value|

      
      issue_id = $ISSUE_REDMINE_ID[value.issue]
     

      customfield = value.jira_id_customfield
      array_project_keys = search_project_from_issue(value.issue)
      custom_field= $CUSTOM_FIELDS[customfield]
      customfields=JiraCustomField.new

      if array_project_keys
        if custom_field

            current_value =nil

            case custom_field.format
              when "string"
                current_value = value.stringvalue
              when "text"
                current_value = value.textvalue
              when "int"
                current_value = value.numbervalue
              when "date"
                current_value = value.datevalue 
              when "list"
                current_value = value.stringvalue
              else
                current_value = ""
            end

          if !customfield_list.include?(customfield)
            customfield_list.push customfield

            identifier  = array_project_keys[2].downcase

            fields_ids[customfield]=customfields.migrate(custom_field, identifier,issue_id,current_value)
           
          else
            field_id= fields_ids[customfield]
            customfields.migrate_value(field_id,issue_id,current_value)
          end
         
        end
      end
    end

  end 

  def self.parse_issues_hierarchy
    result={}
    $doc.elements.each("/*/IssueLink") do |issue_link|
      if issue_link
        id = issue_link["id"]
        il = MyIssueLink.new
        il.jira_id  = issue_link["id"]
        il.jira_source  = issue_link["source"]
        il.jira_destination  = issue_link["destination"]
        
        result[id]=il
      end
    end
    return result
  end


  def self.set_hierarchy
    
    $ISSUE_HIERARCHY.each_value do |issue_link|

      jira_source= issue_link.jira_source
     
      master_id = $ISSUE_REDMINE_ID[jira_source]
      slave_id = $ISSUE_REDMINE_ID[issue_link.jira_destination]
      root_id = $ISSUE_REDMINE_ID[search_hierarchy_root(jira_source)]

      if master_id != root_id
          pp("self.set_hierarchy::::::::::",master_id , root_id)
      end

      if master_id && slave_id && root_id
        
        sql = "update #{Issue.table_name} set parent_id = #{master_id} , root_id = #{root_id}, lft = lft + 1, rgt = rgt + 1  where id = #{slave_id}"
        ActiveRecord::Base.connection.execute(sql)

        if master_id != root_id
          sql1 = "update #{Issue.table_name} set parent_id = #{root_id} , root_id = #{root_id}, lft = lft + 1, rgt = rgt + 1  where id = #{master_id}"
          ActiveRecord::Base.connection.execute(sql1)
          
          sql2 = "update #{Issue.table_name} set rgt = rgt + 1  where id = #{root_id}"
          ActiveRecord::Base.connection.execute(sql2)
  
        else
          sql1 = "update #{Issue.table_name} set rgt = rgt + 1  where id = #{master_id}"
          ActiveRecord::Base.connection.execute(sql1)
  
        end
      end
    end
  end

  def self.search_hierarchy_root(id)
   
    $ISSUE_HIERARCHY.each_value do |issue_link|
      if issue_link.jira_destination==id
        return  issue_link.jira_source
      end
    end

    id
  end
 
end #module JiraMigration



namespace :jira_migration do

  desc "Generates the configuration for the map things from Jira to Redmine"
  task :generate_conf => :environment do
    conf_file = JiraMigration::CONF_FILE
    conf_exists = File.exists?($correct_path + conf_file) # WICHTIG: Pfad löschen für den regulären Gebrauch  conf_file
    if conf_exists
      puts "You already have a conf file"
      print "You want overwrite it ? [y/N] "
      overwrite = STDIN.gets.match(/^y$/i)
    end

    if !conf_exists or overwrite
      # Let's give the user all options to fill out
      options = JiraMigration.get_all_options()

      File.open($correct_path + conf_file, "w"){ |f| f.write(options.to_yaml) }  # WICHTIG: Pfad löschen für den regulären Gebrauch  conf_file

      puts "This migration script needs the migration table to continue "
      puts "Please... fill the map table on the file: '#{conf_file}' and run again the script"
      puts "To start the options again, just remove the file '#{conf_file} and run again the script"
      exit(0)
    end
  end

  desc "Gets the configuration from YAML"
  task :pre_conf => :environment do
    conf_file = JiraMigration::CONF_FILE
   
    conf_exists = File.exists?($correct_path + conf_file)  # WICHTIG: Pfad löschen für den regulären Gebrauch  conf_file

    if !conf_exists 
      Rake::Task['jira_migration:generate_conf'].invoke
    end
    $confs = YAML.load_file($correct_path + conf_file)   # WICHTIG: Pfad löschen für den regulären Gebrauch  conf_file
  end

  desc "Tests all parsers!"
  task :test_all_migrations => [:environment, :pre_conf,
                              :test_parse_projects, 
                              :test_parse_users, 
                              :test_parse_comments, 
                              :test_parse_issues,
                              :test_parse_labels, 
                             ] do
    puts "All parsers was run! :-)"
  end

  desc "do all parsers!"
  task :do_all_migrations => [:environment, :pre_conf,
                              :migrate_issue_status, 
                              :migrate_issue_types, 
                              :migrate_issue_priorities, 
                              :migrate_users, 
                              :migrate_projects, 
                              :read_labels,
                              :migrate_issues, 
                              :migrade_issues_hierarchy,
                              :read_tracker_relation,
                              :migrate_comments, 
                              :migrate_attachments,
                              :migrade_custom_field,
                             ] do
    puts "All migrations done! :-)"
  end

  desc "set tracker relation to project"
  task :read_tracker_relation  do
    
    puts "read tracker relation (may take some time)"

    
    puts "Second step of Third is taken"
    $MIGRATE_TRACKER_STATUS_PROJECT_KEY = JiraMigration.parse_tracker_relation_status_key
    puts "Third step of Third is taken"
    JiraMigration.set_status_relation
    
    puts "Migrated tracker relation to project"
  
  end

  desc "Migrates Jira CustomField to Redmine CustomField"
  task :migrade_custom_field => [:environment, :pre_conf]  do
   
    puts "read 'custom fields' and 'custom fields value' (may take some time)"

    $CUSTOM_FIELDS = JiraMigration.parse_custom_fields
    $CUSTOM_FIELD_OPTIONS = JiraMigration.parse_custom_field_options
    $CUSTOM_FIELD_VALUE = JiraMigration.parse_custom_values
           
    JiraMigration.migrate_custom_fields

    puts "Migrated CustomField to project"
  end


  desc "Migrates Issues Hierarchy"
  task :migrade_issues_hierarchy => [:environment, :pre_conf]  do
   
    puts "read issues hierarchy"

    $ISSUE_HIERARCHY = JiraMigration.parse_issues_hierarchy
    JiraMigration.set_hierarchy
   
    puts "Migrated issues hierarchy to project"
  end


  desc "Migrates Jira Issue Types to Redmine Trackes"
  task :migrate_issue_types => [:environment, :pre_conf] do

    puts "migrates Jira Issue Types to Redmine Trackes (may take some time)"

    JiraMigration.get_jira_issue_types
    types = $confs["types"]
    
    $MIGRATE_TRACKER_STATUS = JiraMigration.parse_tracker_relation_status
   
       
    types.each do |key, value|
      t = Tracker.where(name: value).first_or_create
     
      default_status_id=JiraMigration.parse_tracker_default_status(key)
     
      t.default_status_id = default_status_id
      t.save!
      t.reload
      $MIGRATED_ISSUE_TYPES[key] = t
    end
    
    puts "Migrated issue types"
  end

  desc "Migrates Jira Issue Status to Redmine Status"
  task :migrate_issue_status => [:environment, :pre_conf] do
    JiraMigration.get_jira_status()
   
    status = $confs["status"]
   
    status.each do |key, value|

      s= IssueStatus.where(name: key).first_or_create(name: value)
      category= $MIGRATE_ISSUE_STATUS_CATEGORY[key] 
      s.is_closed = true if category == "3"
      s.save!
      s.reload
      $MIGRATED_ISSUE_STATUS[key] = s
    end
    
    puts "Migrated issue status"
  end

 

  desc "Migrates Jira Issue Priorities to Redmine Priorities"
  task :migrate_issue_priorities => [:environment, :pre_conf] do
    JiraMigration.get_jira_priorities()
    priorities = $confs["priorities"]
    priorities.each do |key, value|
      p = IssuePriority.where(name: key).first_or_create(name: value)
      p.save!
      p.reload
      $MIGRATED_ISSUE_PRIORITIES[key] = p
      end
     
   
    puts "Migrated issue priorities"
  end

  desc "Migrates Jira Projects to Redmine Projects"
  task :migrate_projects => :environment do
    puts "start to migrates Jira Projects to Redmine Projects  (may take some time)"
    $MIGRATED_TRACKER_PROJECT_BY_ID = JiraMigration.parse_tracker_relation
    projects = JiraMigration.parse_projects()
    projects.each do |p|
      p.migrate
    end
  end

  desc "Migrates Jira label"
  task :read_labels => :environment do
    puts "start to migrates Jira label"
 
    $LABEL = JiraMigration.parse_label()
   
  end

  desc "Migrates Jira Users to Redmine Users"
  task :migrate_users => :environment do
    puts "start to migrates Jira Users to Redmine Users"

    users = JiraMigration.parse_users()
    users.each do |u|
      u.migrate
    end
    puts "start to anonymous Jira Users to Redmine Users"
    logIds = JiraMigration.parse_anonymous_users()
    JiraMigration.create_users_by_logIds(logIds)
        
    JiraMigration.create_alias

  end


  desc "Migrates Jira Issues to Redmine Issues"
  task :migrate_issues => :environment do
    issues = JiraMigration.parse_issues()
   
    puts "start to migrates Jira Issues to Redmine Issues (may take some time)"
    issues.each do |i|
      pp("Migrates Jira Issues to Redmine Issues", i)
      i.migrate 
    end
    
  end

  desc "Migrates Jira Issues Comments to Redmine Issues Journals (Notes)"
  task :migrate_comments => :environment do
      comments = JiraMigration.parse_comments()
      comments.each do |c|
        c.migrate        
      end
      puts "Migrates Jira Issues Comments to Redmine Issues Journals (Notes)"
  end

  desc "Migrates Jira Issues Attachments to Redmine Attachments"
  task :migrate_attachments => :environment do
     
    attachs = JiraMigration.parse_attachments()
    attachs.each do |a|   
        a.migrate
    end
  end
 


  # Tests.....
  desc "Just pretty print Jira Projects on screen"
  task :test_parse_projects => :environment do
    projects = JiraMigration.parse_projects()
    projects.each {|p| pp(p.run_all_redmine_fields) }
  end

  desc "Just pretty print Jira Users on screen"
  task :test_parse_users => :environment do
    users = JiraMigration.parse_users()
    users.each {|u| pp( u.run_all_redmine_fields) }
  end

  desc "Just pretty print Jira Comments on screen"
  task :test_parse_comments => :environment do
    comments = JiraMigration.parse_comments()
    comments.each {|c| pp( c.run_all_redmine_fields) }
  end

  desc "Just pretty print Jira Issues on screen"
  task :test_parse_issues => :environment do
    issues = JiraMigration.parse_issues()

    issues.each {|i| pp( i.run_all_redmine_fields) }
  end

  desc "Just pretty print Jira Label on screen"
  task :test_parse_labels => :environment do
    labels = JiraMigration.parse_label()
    labels.each {|l| pp( l) }
  end

end #end namespace
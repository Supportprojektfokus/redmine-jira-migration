@ECHO OFF
SETLOCAL

REM Copy map_jira_to_redmine.yml to the running container
docker cp C:\Users\Heribert\Redmine_Desy\map_jira_to_redmine.yml redmine_desy-redmine-1:/usr/src/redmine/


REM Run migrations for redmine
ocker exec -it redmine_desy-redmine-1 bundle exec rake jira_migration:do_all_migrations RAILS_ENV=production

ENDLOCAL
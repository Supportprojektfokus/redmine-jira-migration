# encoding: utf-8
require_dependency 'sidebar_hook_listener'

Redmine::Plugin.register :sidebar_hide do
  name 'Sidebar Hide Plugin'
  author 'Heribert Gasparoli'
  description 'This plugin provides ability to hide right sidebar'
  version '0.0.8'
  url 'https://projektfokus.ch'
  author_url 'https://projektfokus.ch'
end

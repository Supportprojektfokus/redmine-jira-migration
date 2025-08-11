@echo off
setlocal

echo Installing plugin dependencies...
docker exec redmine_desy-redmine-1 bundle install

echo Running migrations for all plugins...
docker exec redmine_desy-redmine-1 rake redmine:plugins:migrate

echo Restarting Redmine container...
docker restart redmine_desy-redmine-1

echo All plugins have been initialized and the container has been restarted.
endlocal
pause

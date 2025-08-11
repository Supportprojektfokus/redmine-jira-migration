@ECHO OFF
SETLOCAL

REM Stop all running containers
FOR /f "tokens=*" %%i IN ('docker ps -aq') DO docker stop %%i

REM Remove all stopped containers
FOR /f "tokens=*" %%i IN ('docker ps -aq') DO docker rm %%i

REM Remove all Docker images
FOR /f "tokens=*" %%i IN ('docker images -q') DO docker rmi %%i

REM Bring down the Docker compose and remove images
docker-compose down --rmi all -v

REM Start the Docker compose services
docker-compose up -d


REM Copy additional rake tasks
docker cp C:\Users\Heribert\Redmine_Desy\migrate_jira.rake redmine_desy-redmine-1:/usr/src/redmine/lib/tasks/

REM Copy entities.xml to the running container
docker cp C:\Users\Heribert\Redmine_Desy\entities.xml redmine_desy-redmine-1:/usr/src/redmine/

REM Run database migrations for redmine
docker-compose run redmine rake db:migrate

ENDLOCAL

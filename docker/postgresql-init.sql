-- Only run by the postgres image when it creates a new data directory.
-- The game role owns the SWG database and has no cluster administration rights.
\getenv game_password SWG_PG_PASSWORD
create role swg login password :'game_password';
alter database swg owner to swg;
revoke create on schema public from public;

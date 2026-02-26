from flask_mysqldb import MySQL
from flask_bcrypt import Bcrypt

# Shared across all route files
mysql  = MySQL()
bcrypt = Bcrypt()
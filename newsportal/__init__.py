try:
    import pymysql
    pymysql.install_as_MySQLdb()
except Exception:
    # Allow running commands that don't need DB driver installed yet
    pass


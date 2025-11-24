
# FOR  TOPIC
CREATE_TOPIC = (
    "CREATE TABLE `{}` ("
    "id INT AUTO_INCREMENT, "
    "title VARCHAR(100) UNIQUE, "
    "mode VARCHAR(100), "
    "link VARCHAR(500), "
    "PRIMARY KEY (id)"
    ")"
)


# FOR USER
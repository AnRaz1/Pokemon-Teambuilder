CREATE TABLE IF NOT EXISTS user_accounts (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(255) NOT NULL,
    password VARCHAR(255) NOT NULL
);

INSERT INTO user_accounts (username, password) VALUES ("mike123", "mikepassword");
INSERT INTO user_accounts (username, password) VALUES ("samantha", "sampassword");
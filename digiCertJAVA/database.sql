CREATE DATABASE IF NOT EXISTS digiCertJAVA_db;
USE digiCertJAVA_db;

CREATE TABLE IF NOT EXISTS users (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    username      VARCHAR(50) NOT NULL UNIQUE,
    password_hash CHAR(64)    NOT NULL
);

CREATE TABLE IF NOT EXISTS certificates (
    id             VARCHAR(20) PRIMARY KEY,
    holder_name    VARCHAR(100) NOT NULL,
    course         VARCHAR(100) NOT NULL,
    institution    VARCHAR(100) NOT NULL,
    grade          VARCHAR(50)  NOT NULL,
    issue_date     DATE         NOT NULL,
    expiry_date    DATE         NOT NULL,
    status         VARCHAR(20)  NOT NULL DEFAULT 'ACTIVE',
    signature      CHAR(64)     NOT NULL,
    revoked_reason TEXT
);

INSERT INTO users (username, password_hash)
VALUES ('admin', '240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9');

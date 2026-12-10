CREATE TABLE branches (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    branch_id INTEGER REFERNCES branches(id),
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    pwd_hash TEXT NOT NULL UNIQUE,
    role TEXT NOT NULL
);

CREATE TABLE stock (
    product_id INTEGER,
    branch_id INTEGER,
    quantity  INTEGER NOT NULL DEFAULT 0 CHECK (quantity >=0),
    PRIMARY KEY(product_id, branch_id),
    FOREIGN KEY(branch_id) REFERENCES branches(id)
);

-- SQLite adaptation of the original FlowerShop MySQL schema.
CREATE TABLE Customer (
    customer_id INTEGER PRIMARY KEY,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    email TEXT,
    phone TEXT,
    address TEXT
);

CREATE TABLE Flower (
    flower_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    color TEXT,
    type TEXT,
    season TEXT,
    region TEXT,
    price NUMERIC NOT NULL CHECK (typeof(price) IN ('integer', 'real') AND price >= 0)
);

CREATE TABLE Bouquet (
    bouquet_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    style TEXT,
    price NUMERIC NOT NULL CHECK (typeof(price) IN ('integer', 'real') AND price >= 0)
);

CREATE TABLE Shop (
    shop_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    location TEXT
);

CREATE TABLE Florist (
    florist_id INTEGER PRIMARY KEY,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    position TEXT,
    shop_id INTEGER NOT NULL,
    FOREIGN KEY (shop_id) REFERENCES Shop(shop_id)
);

CREATE TABLE CustomerOrder (
    order_id INTEGER PRIMARY KEY,
    total_amount NUMERIC NOT NULL CHECK (typeof(total_amount) IN ('integer', 'real') AND total_amount >= 0),
    order_date TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'completed', 'cancelled')),
    customer_id INTEGER NOT NULL,
    florist_id INTEGER NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES Customer(customer_id),
    FOREIGN KEY (florist_id) REFERENCES Florist(florist_id)
);

CREATE TABLE OrderDetail (
    order_detail_id INTEGER PRIMARY KEY,
    quantity INTEGER NOT NULL CHECK (typeof(quantity) = 'integer' AND quantity > 0),
    order_id INTEGER NOT NULL,
    bouquet_id INTEGER NOT NULL,
    FOREIGN KEY (order_id) REFERENCES CustomerOrder(order_id),
    FOREIGN KEY (bouquet_id) REFERENCES Bouquet(bouquet_id)
);

CREATE TABLE Sale (
    sale_id INTEGER PRIMARY KEY,
    sale_date TEXT NOT NULL,
    order_id INTEGER NOT NULL UNIQUE,
    FOREIGN KEY (order_id) REFERENCES CustomerOrder(order_id)
);

CREATE TABLE Composition (
    bouquet_id INTEGER NOT NULL,
    flower_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL CHECK (typeof(quantity) = 'integer' AND quantity > 0),
    PRIMARY KEY (bouquet_id, flower_id),
    FOREIGN KEY (bouquet_id) REFERENCES Bouquet(bouquet_id),
    FOREIGN KEY (flower_id) REFERENCES Flower(flower_id)
);

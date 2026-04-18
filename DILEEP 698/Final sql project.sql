# Group 6
# Members: Rudresh Kale, Aditi Jha, Nikshit, Dileep

# DROP TABLES (child tables first, then parent tables)

DROP TABLE IF EXISTS Financial_Report;
DROP TABLE IF EXISTS Transaction;
DROP TABLE IF EXISTS Order_Item;
DROP TABLE IF EXISTS Order_table;
DROP TABLE IF EXISTS Cart_Item;
DROP TABLE IF EXISTS Cart;
DROP TABLE IF EXISTS Wishlist;
DROP TABLE IF EXISTS Table_Booking;
DROP TABLE IF EXISTS Booking_Type;
DROP TABLE IF EXISTS Inventory;
DROP TABLE IF EXISTS Game;
DROP TABLE IF EXISTS Genre;
DROP TABLE IF EXISTS Platform;
DROP TABLE IF EXISTS Customer;
DROP TABLE IF EXISTS Staff;
DROP TABLE IF EXISTS User_Account;

# Create the tables
CREATE TABLE IF NOT EXISTS User_Account (
    User_ID INT AUTO_INCREMENT PRIMARY KEY,
    Email VARCHAR(100) NOT NULL UNIQUE,
    Password_Hash VARCHAR(255) NOT NULL,
    Is_Active TINYINT(1) DEFAULT 1,
    Role ENUM('Customer', 'Admin') NOT NULL,
    Created_At DATETIME DEFAULT CURRENT_TIMESTAMP,
    Last_Login DATETIME
);

CREATE TABLE IF NOT EXISTS Genre (
    Genre_ID INT AUTO_INCREMENT PRIMARY KEY,
    Name VARCHAR(50) NOT NULL,
    Description VARCHAR(255)
);

CREATE TABLE IF NOT EXISTS Platform (
    Platform_ID INT AUTO_INCREMENT PRIMARY KEY,
    Name VARCHAR(50) NOT NULL,
    Manufacturer VARCHAR(100)
);

CREATE TABLE IF NOT EXISTS Booking_Type (
    Booking_Type_ID INT AUTO_INCREMENT PRIMARY KEY,
    Type_Name VARCHAR(100) NOT NULL,
    Description VARCHAR(255)
);
# CREATE CUSTOMER AND STAFF (depend on User_Account)
CREATE TABLE IF NOT EXISTS Customer (
    Customer_ID INT AUTO_INCREMENT PRIMARY KEY,
    First_Name VARCHAR(50) NOT NULL,
    Last_Name VARCHAR(50) NOT NULL,
    Date_OF_Birth DATE,
    Street_Address VARCHAR(150),
    City VARCHAR(50),
    State VARCHAR(50),
    Zip_Code VARCHAR(10),
    Phone_Number VARCHAR(20),
    Email_Address VARCHAR(100),
    Registration_Date DATE,
    Account_Status ENUM('Active', 'Inactive', 'Suspended') DEFAULT 'Active',
    User_ID INT NOT NULL,
    FOREIGN KEY (User_ID) REFERENCES User_Account(User_ID)
);

CREATE TABLE IF NOT EXISTS Staff (
    Staff_ID INT AUTO_INCREMENT PRIMARY KEY,
    First_Name VARCHAR(50) NOT NULL,
    Last_Name VARCHAR(50) NOT NULL,
    Date_OF_Birth DATE,
    Street_Address VARCHAR(150),
    City VARCHAR(50),
    State VARCHAR(50),
    Zip_Code VARCHAR(10),
    Phone_Number VARCHAR(20),
    Email_Address VARCHAR(100),
    Hire_Date DATE,
    User_ID INT NOT NULL,
    FOREIGN KEY (User_ID) REFERENCES User_Account(User_ID)
);

# CREATE GAME (depends on Genre and Platform)

CREATE TABLE IF NOT EXISTS Game (
    Game_ID INT AUTO_INCREMENT PRIMARY KEY,
    Title VARCHAR(150) NOT NULL,
    Genre_ID INT NOT NULL,
    Platform_ID INT NOT NULL,
    Release_Date DATE,
    Age_Rating VARCHAR(10),
    Price DECIMAL(10,2),
    Developer VARCHAR(100),
    Publisher VARCHAR(100),
    Description TEXT,
    FOREIGN KEY (Genre_ID) REFERENCES Genre(Genre_ID),
    FOREIGN KEY (Platform_ID) REFERENCES Platform(Platform_ID)
);

# CREATE INVENTORY (depends on Game and Staff)

CREATE TABLE IF NOT EXISTS Inventory (
    Inventory_ID INT AUTO_INCREMENT PRIMARY KEY,
    Stock_Quantity INT DEFAULT 0,
    Reorder_Level INT DEFAULT 10,
    Last_Restocked_Date DATE,
    Staff_ID INT,
    Game_ID INT NOT NULL,
    FOREIGN KEY (Staff_ID) REFERENCES Staff(Staff_ID),
    FOREIGN KEY (Game_ID) REFERENCES Game(Game_ID)
);

# CREATE CART (depends on Customer)

CREATE TABLE IF NOT EXISTS Cart (
    Cart_ID INT AUTO_INCREMENT PRIMARY KEY,
    Customer_ID INT NOT NULL,
    Created_At DATETIME DEFAULT CURRENT_TIMESTAMP,
    Update_At DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (Customer_ID) REFERENCES Customer(Customer_ID)
);

# CREATE CART_ITEM (depends on Cart and Game)


CREATE TABLE IF NOT EXISTS Cart_Item (
    Cart_Item_ID INT AUTO_INCREMENT PRIMARY KEY,
    Cart_ID INT NOT NULL,
    Game_ID INT NOT NULL,
    Quantity INT DEFAULT 1,
    Added_Date DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (Cart_ID) REFERENCES Cart(Cart_ID),
    FOREIGN KEY (Game_ID) REFERENCES Game(Game_ID)
);

# CREATE WISHLIST (depends on Customer and Game)

CREATE TABLE IF NOT EXISTS Wishlist (
    Wishlist_ID INT AUTO_INCREMENT PRIMARY KEY,
    Customer_ID INT NOT NULL,
    Game_ID INT NOT NULL,
    Date DATE,
    FOREIGN KEY (Customer_ID) REFERENCES Customer(Customer_ID),
    FOREIGN KEY (Game_ID) REFERENCES Game(Game_ID)
);

# CREATE ORDER (depends on Customer and Cart)

CREATE TABLE IF NOT EXISTS Order_table (
    Order_ID INT AUTO_INCREMENT PRIMARY KEY,
    Cart_ID INT,
    Order_Date DATETIME DEFAULT CURRENT_TIMESTAMP,
    Total_Amount DECIMAL(10,2),
    Status ENUM('Pending', 'Confirmed', 'Cancelled', 'Completed') DEFAULT 'Pending',
    Customer_ID INT NOT NULL,
    FOREIGN KEY (Cart_ID) REFERENCES Cart(Cart_ID),
    FOREIGN KEY (Customer_ID) REFERENCES Customer(Customer_ID)
);

# CREATE ORDER_ITEM (depends on Order and Game)


CREATE TABLE IF NOT EXISTS Order_Item (
    Order_Item_ID INT AUTO_INCREMENT PRIMARY KEY,
    Order_ID INT NOT NULL,
    Game_ID INT NOT NULL,
    Quantity INT DEFAULT 1,
    Unit_Price DECIMAL(10,2),
    FOREIGN KEY (Order_ID) REFERENCES Order_table(Order_ID),
    FOREIGN KEY (Game_ID) REFERENCES Game(Game_ID)
);

# CREATE TRANSACTION (depends on Order)

CREATE TABLE IF NOT EXISTS Transaction (
    Transaction_ID INT AUTO_INCREMENT PRIMARY KEY,
    Order_ID INT NOT NULL,
    Amount DECIMAL(10,2),
    Date DATETIME DEFAULT CURRENT_TIMESTAMP,
    Payment_Method ENUM('Credit Card', 'Debit Card', 'PayPal', 'Gift Card') NOT NULL,
    Payment_Status ENUM('Pending', 'Completed', 'Failed', 'Refunded') DEFAULT 'Pending',
    FOREIGN KEY (Order_ID) REFERENCES Order_table(Order_ID)
);

# CREATE TABLE_BOOKING (depends on Customer, Staff, Booking_Type)


CREATE TABLE IF NOT EXISTS Table_Booking (
    Booking_ID INT AUTO_INCREMENT PRIMARY KEY,
    Team_Name VARCHAR(100) NOT NULL,
    Booking_Date DATE NOT NULL,
    Fee DECIMAL(10,2),
    Status ENUM('Pending', 'Approved', 'Rejected', 'Cancelled') DEFAULT 'Pending',
    Approved_By INT,
    Booking_Type_ID INT NOT NULL,
    Customer_ID INT NOT NULL,
    FOREIGN KEY (Approved_By) REFERENCES Staff(Staff_ID),
    FOREIGN KEY (Booking_Type_ID) REFERENCES Booking_Type(Booking_Type_ID),
    FOREIGN KEY (Customer_ID) REFERENCES Customer(Customer_ID)
);

# CREATE FINANCIAL_REPORT (depends on Staff)

CREATE TABLE IF NOT EXISTS Financial_Report (
    Report_ID INT AUTO_INCREMENT PRIMARY KEY,
    Net_Profit DECIMAL(12,2),
    Staff_ID INT NOT NULL,
    Report_Type VARCHAR(50),
    Start_Date DATE,
    End_Date DATE,
    Total_Revenue DECIMAL(12,2),
    Total_Expense DECIMAL(12,2),
    FOREIGN KEY (Staff_ID) REFERENCES Staff(Staff_ID)
);

#Populate the tables
INSERT INTO User_Account (Email, Password_Hash, Is_Active, Role, Created_At, Last_Login) VALUES
('rudresh.kale@email.com', 'hashed_pw_001', 1, 'Customer', '2023-01-10 09:00:00', '2024-03-15 10:00:00'),
('aditi.jha@email.com', 'hashed_pw_002', 1, 'Customer', '2023-01-12 10:00:00', '2024-03-14 11:00:00'),
('dileep.pisati@email.com', 'hashed_pw_003', 1, 'Customer', '2023-01-15 11:00:00', '2024-03-13 12:00:00'),
('nikshith.puram@email.com', 'hashed_pw_004', 1, 'Customer', '2023-01-18 12:00:00', '2024-03-12 13:00:00'),
('james.wilson@email.com', 'hashed_pw_005', 1, 'Customer', '2023-02-01 09:00:00', '2024-03-10 10:00:00'),
('sarah.johnson@email.com', 'hashed_pw_006', 1, 'Customer', '2023-02-10 10:00:00', '2024-03-09 11:00:00'),
('michael.brown@email.com', 'hashed_pw_007', 1, 'Customer', '2023-02-15 11:00:00', '2024-03-08 12:00:00'),
('emily.davis@email.com', 'hashed_pw_008', 1, 'Customer', '2023-03-01 09:00:00', '2024-03-07 10:00:00'),
('daniel.martinez@email.com', 'hashed_pw_009', 1, 'Customer', '2023-03-10 10:00:00', '2024-03-06 11:00:00'),
('jessica.taylor@email.com', 'hashed_pw_010', 1, 'Customer', '2023-03-20 11:00:00', '2024-03-05 12:00:00'),
('christopher.anderson@email.com', 'hashed_pw_011', 1, 'Customer', '2023-04-01 09:00:00', '2024-03-04 10:00:00'),
('ashley.thomas@email.com', 'hashed_pw_012', 1, 'Customer', '2023-04-10 10:00:00', '2024-03-03 11:00:00'),
('matthew.jackson@email.com', 'hashed_pw_013', 1, 'Customer', '2023-04-20 11:00:00', '2024-03-02 12:00:00'),
('amanda.white@email.com', 'hashed_pw_014', 1, 'Customer', '2023-05-01 09:00:00', '2024-03-01 10:00:00'),
('joshua.harris@email.com', 'hashed_pw_015', 1, 'Customer', '2023-05-10 10:00:00', '2024-02-29 11:00:00'),
('stephanie.martin@email.com', 'hashed_pw_016', 1, 'Customer', '2023-05-20 11:00:00', '2024-02-28 12:00:00'),
('andrew.garcia@email.com', 'hashed_pw_017', 1, 'Customer', '2023-06-01 09:00:00', '2024-02-27 10:00:00'),
('melissa.rodriguez@email.com', 'hashed_pw_018', 1, 'Customer', '2023-06-10 10:00:00', '2024-02-26 11:00:00'),
('ryan.lewis@email.com', 'hashed_pw_019', 1, 'Customer', '2023-06-20 11:00:00', '2024-02-25 12:00:00'),
('kevin.lee@email.com', 'hashed_pw_020', 1, 'Customer', '2023-07-01 09:00:00', '2024-02-24 10:00:00'),
('lauren.walker@email.com', 'hashed_pw_021', 1, 'Customer', '2023-07-10 10:00:00', '2024-02-23 11:00:00'),
('brandon.hall@email.com', 'hashed_pw_022', 1, 'Customer', '2023-07-20 11:00:00', '2024-02-22 12:00:00'),
('nicole.allen@email.com', 'hashed_pw_023', 1, 'Customer', '2023-08-01 09:00:00', '2024-02-21 10:00:00'),
('tyler.young@email.com', 'hashed_pw_024', 1, 'Customer', '2023-08-10 10:00:00', '2024-02-20 11:00:00'),
('rachel.hernandez@email.com', 'hashed_pw_025', 1, 'Customer', '2023-08-20 11:00:00', '2024-02-19 12:00:00'),
('austin.king@email.com', 'hashed_pw_026', 1, 'Customer', '2023-09-01 09:00:00', '2024-02-18 10:00:00'),
('brittany.wright@email.com', 'hashed_pw_027', 1, 'Customer', '2023-09-10 10:00:00', '2024-02-17 11:00:00'),
('zachary.scott@email.com', 'hashed_pw_028', 1, 'Customer', '2023-09-20 11:00:00', '2024-02-16 12:00:00'),
('samantha.torres@email.com', 'hashed_pw_029', 1, 'Customer', '2023-10-01 09:00:00', '2024-02-15 10:00:00'),
('jonathan.nguyen@email.com', 'hashed_pw_030', 1, 'Customer', '2023-10-10 10:00:00', '2024-02-14 11:00:00'),
('megan.campbell@email.com', 'hashed_pw_031', 1, 'Customer', '2023-10-20 11:00:00', '2024-02-13 12:00:00'),
('jacob.mitchell@email.com', 'hashed_pw_032', 1, 'Customer', '2023-11-01 09:00:00', '2024-02-12 10:00:00'),
('kayla.perez@email.com', 'hashed_pw_033', 1, 'Customer', '2023-11-10 10:00:00', '2024-02-11 11:00:00'),
('nathan.roberts@email.com', 'hashed_pw_034', 1, 'Customer', '2023-11-20 11:00:00', '2024-02-10 12:00:00'),
('victoria.turner@email.com', 'hashed_pw_035', 1, 'Customer', '2023-12-01 09:00:00', '2024-02-09 10:00:00'),
('justin.phillips@email.com', 'hashed_pw_036', 1, 'Customer', '2023-12-10 10:00:00', '2024-02-08 11:00:00'),
('hannah.evans@email.com', 'hashed_pw_037', 1, 'Customer', '2023-12-20 11:00:00', '2024-02-07 12:00:00'),
('alex.edwards@email.com', 'hashed_pw_038', 1, 'Customer', '2024-01-05 09:00:00', '2024-02-06 10:00:00'),
('olivia.collins@email.com', 'hashed_pw_039', 1, 'Customer', '2024-01-15 10:00:00', '2024-02-05 11:00:00'),
('ethan.stewart@email.com', 'hashed_pw_040', 1, 'Customer', '2024-01-25 11:00:00', '2024-02-04 12:00:00'),
('admin.john@gamestore.com', 'hashed_adm_001', 1, 'Admin', '2022-06-01 09:00:00', '2024-03-15 08:00:00'),
('admin.lisa@gamestore.com', 'hashed_adm_002', 1, 'Admin', '2022-07-01 09:00:00', '2024-03-14 08:00:00'),
('admin.mark@gamestore.com', 'hashed_adm_003', 1, 'Admin', '2022-08-01 09:00:00', '2024-03-13 08:00:00'),
('admin.karen@gamestore.com', 'hashed_adm_004', 1, 'Admin', '2022-09-01 09:00:00', '2024-03-12 08:00:00'),
('admin.peter@gamestore.com', 'hashed_adm_005', 1, 'Admin', '2022-10-01 09:00:00', '2024-03-11 08:00:00'),
('admin.susan@gamestore.com', 'hashed_adm_006', 1, 'Admin', '2022-11-01 09:00:00', '2024-03-10 08:00:00'),
('admin.david@gamestore.com', 'hashed_adm_007', 1, 'Admin', '2022-12-01 09:00:00', '2024-03-09 08:00:00'),
('admin.nancy@gamestore.com', 'hashed_adm_008', 1, 'Admin', '2023-01-01 09:00:00', '2024-03-08 08:00:00'),
('admin.robert@gamestore.com', 'hashed_adm_009', 1, 'Admin', '2023-02-01 09:00:00', '2024-03-07 08:00:00'),
('admin.patricia@gamestore.com', 'hashed_adm_010', 1, 'Admin', '2023-03-01 09:00:00', '2024-03-06 08:00:00');


# STAFF (10 records, User_ID 41-50 are admins)

INSERT INTO Staff (First_Name, Last_Name, Date_OF_Birth, Street_Address, City, State, Zip_Code, Phone_Number, Email_Address, Hire_Date, User_ID) VALUES
('John', 'Mitchell', '1985-03-15', '123 Main Street', 'New York', 'NY', '10001', '212-555-0101', 'admin.john@gamestore.com', '2022-06-01', 41),
('Lisa', 'Chen', '1990-07-22', '456 Oak Avenue', 'Los Angeles', 'CA', '90001', '213-555-0102', 'admin.lisa@gamestore.com', '2022-07-01', 42),
('Mark', 'Thompson', '1988-11-08', '789 Pine Road', 'Chicago', 'IL', '60601', '312-555-0103', 'admin.mark@gamestore.com', '2022-08-01', 43),
('Karen', 'Williams', '1992-04-30', '321 Elm Street', 'Houston', 'TX', '77001', '713-555-0104', 'admin.karen@gamestore.com', '2022-09-01', 44),
('Peter', 'Davis', '1987-09-14', '654 Maple Drive', 'Phoenix', 'AZ', '85001', '602-555-0105', 'admin.peter@gamestore.com', '2022-10-01', 45),
('Susan', 'Parker', '1983-06-20', '987 Cedar Lane', 'Philadelphia', 'PA', '19101', '215-555-0106', 'admin.susan@gamestore.com', '2022-11-01', 46),
('David', 'Brooks', '1991-01-17', '147 Birch Blvd', 'San Antonio', 'TX', '78201', '210-555-0107', 'admin.david@gamestore.com', '2022-12-01', 47),
('Nancy', 'Foster', '1986-08-05', '258 Walnut Way', 'San Diego', 'CA', '92101', '619-555-0108', 'admin.nancy@gamestore.com', '2023-01-01', 48),
('Robert', 'Hughes', '1989-12-25', '369 Spruce Street', 'Dallas', 'TX', '75201', '214-555-0109', 'admin.robert@gamestore.com', '2023-02-01', 49),
('Patricia', 'Long', '1993-03-11', '741 Aspen Court', 'San Jose', 'CA', '95101', '408-555-0110', 'admin.patricia@gamestore.com', '2023-03-01', 50);


# CUSTOMER (40 records, User_ID 1-40)

INSERT INTO Customer (First_Name, Last_Name, Date_OF_Birth, Street_Address, City, State, Zip_Code, Phone_Number, Email_Address, Registration_Date, Account_Status, User_ID) VALUES
('Rudresh', 'Kale', '1999-05-12', '101 Campus Drive', 'Mount Pleasant', 'MI', '48858', '989-555-2001', 'rudresh.kale@email.com', '2023-01-10', 'Active', 1),
('Aditi', 'Jha', '2000-08-25', '202 University Ave', 'Mount Pleasant', 'MI', '48858', '989-555-2002', 'aditi.jha@email.com', '2023-01-12', 'Active', 2),
('Dileep', 'Pisati', '1998-11-30', '303 College Road', 'Mount Pleasant', 'MI', '48858', '989-555-2003', 'dileep.pisati@email.com', '2023-01-15', 'Active', 3),
('Nikshith', 'Puram', '2001-03-18', '404 Scholar Lane', 'Mount Pleasant', 'MI', '48858', '989-555-2004', 'nikshith.puram@email.com', '2023-01-18', 'Active', 4),
('James', 'Wilson', '1995-06-15', '100 Gamer Lane', 'New York', 'NY', '10002', '212-555-1005', 'james.wilson@email.com', '2023-02-01', 'Active', 5),
('Sarah', 'Johnson', '1998-02-28', '200 Player Street', 'Los Angeles', 'CA', '90002', '213-555-1006', 'sarah.johnson@email.com', '2023-02-10', 'Active', 6),
('Michael', 'Brown', '1993-09-10', '300 Quest Avenue', 'Chicago', 'IL', '60602', '312-555-1007', 'michael.brown@email.com', '2023-02-15', 'Active', 7),
('Emily', 'Davis', '2000-12-05', '400 Victory Road', 'Houston', 'TX', '77002', '713-555-1008', 'emily.davis@email.com', '2023-03-01', 'Active', 8),
('Daniel', 'Martinez', '1996-07-20', '500 Level Up Blvd', 'Phoenix', 'AZ', '85002', '602-555-1009', 'daniel.martinez@email.com', '2023-03-10', 'Active', 9),
('Jessica', 'Taylor', '1994-03-18', '600 Console Court', 'Philadelphia', 'PA', '19102', '215-555-1010', 'jessica.taylor@email.com', '2023-03-20', 'Active', 10),
('Christopher', 'Anderson', '1997-11-25', '700 Controller Way', 'San Antonio', 'TX', '78202', '210-555-1011', 'christopher.anderson@email.com', '2023-04-01', 'Active', 11),
('Ashley', 'Thomas', '1999-08-14', '800 Joystick Drive', 'San Diego', 'CA', '92102', '619-555-1012', 'ashley.thomas@email.com', '2023-04-10', 'Active', 12),
('Matthew', 'Jackson', '1992-05-03', '900 Pixel Place', 'Dallas', 'TX', '75202', '214-555-1013', 'matthew.jackson@email.com', '2023-04-20', 'Active', 13),
('Amanda', 'White', '2001-01-22', '1000 Sprite Street', 'San Jose', 'CA', '95102', '408-555-1014', 'amanda.white@email.com', '2023-05-01', 'Active', 14),
('Joshua', 'Harris', '1995-10-30', '1100 Dungeon Road', 'Austin', 'TX', '78702', '512-555-1015', 'joshua.harris@email.com', '2023-05-10', 'Active', 15),
('Stephanie', 'Martin', '1998-04-17', '1200 Loot Lane', 'Jacksonville', 'FL', '32202', '904-555-1016', 'stephanie.martin@email.com', '2023-05-20', 'Active', 16),
('Andrew', 'Garcia', '1993-08-09', '1300 Respawn Ave', 'Columbus', 'OH', '43202', '614-555-1017', 'andrew.garcia@email.com', '2023-06-01', 'Active', 17),
('Melissa', 'Rodriguez', '1996-12-31', '1400 Checkpoint Blvd', 'Charlotte', 'NC', '28202', '704-555-1018', 'melissa.rodriguez@email.com', '2023-06-10', 'Active', 18),
('Ryan', 'Lewis', '2000-06-08', '1500 Boss Fight Court', 'Indianapolis', 'IN', '46202', '317-555-1019', 'ryan.lewis@email.com', '2023-06-20', 'Active', 19),
('Kevin', 'Lee', '1994-02-14', '1600 Arcade Street', 'Seattle', 'WA', '98102', '206-555-1020', 'kevin.lee@email.com', '2023-07-01', 'Active', 20),
('Lauren', 'Walker', '1997-09-27', '1700 Sandbox Road', 'Denver', 'CO', '80202', '303-555-1021', 'lauren.walker@email.com', '2023-07-10', 'Active', 21),
('Brandon', 'Hall', '1991-03-05', '1800 Headset Drive', 'Washington', 'DC', '20002', '202-555-1022', 'brandon.hall@email.com', '2023-07-20', 'Active', 22),
('Nicole', 'Allen', '1999-07-19', '1900 Speedrun Way', 'Nashville', 'TN', '37202', '615-555-1023', 'nicole.allen@email.com', '2023-08-01', 'Active', 23),
('Tyler', 'Young', '2002-11-11', '2000 Combo Court', 'Louisville', 'KY', '40202', '502-555-1024', 'tyler.young@email.com', '2023-08-10', 'Active', 24),
('Rachel', 'Hernandez', '1996-04-23', '2100 Lore Lane', 'Portland', 'OR', '97202', '503-555-1025', 'rachel.hernandez@email.com', '2023-08-20', 'Active', 25),
('Austin', 'King', '1993-01-16', '2200 Guild Street', 'Las Vegas', 'NV', '89102', '702-555-1026', 'austin.king@email.com', '2023-09-01', 'Active', 26),
('Brittany', 'Wright', '1998-08-08', '2300 Raid Road', 'Memphis', 'TN', '38102', '901-555-1027', 'brittany.wright@email.com', '2023-09-10', 'Active', 27),
('Zachary', 'Scott', '2001-05-30', '2400 Patch Drive', 'Baltimore', 'MD', '21202', '410-555-1028', 'zachary.scott@email.com', '2023-09-20', 'Active', 28),
('Samantha', 'Torres', '1995-02-12', '2500 Update Blvd', 'Milwaukee', 'WI', '53202', '414-555-1029', 'samantha.torres@email.com', '2023-10-01', 'Active', 29),
('Jonathan', 'Nguyen', '1997-06-14', '2600 Respawn Road', 'Albuquerque', 'NM', '87102', '505-555-1030', 'jonathan.nguyen@email.com', '2023-10-10', 'Active', 30),
('Megan', 'Campbell', '2000-09-03', '2700 Drop Zone Ave', 'Tucson', 'AZ', '85702', '520-555-1031', 'megan.campbell@email.com', '2023-10-20', 'Active', 31),
('Jacob', 'Mitchell', '1994-12-19', '2800 Power Up Lane', 'Fresno', 'CA', '93702', '559-555-1032', 'jacob.mitchell@email.com', '2023-11-01', 'Active', 32),
('Kayla', 'Perez', '1999-03-27', '2900 Spawn Point St', 'Sacramento', 'CA', '95802', '916-555-1033', 'kayla.perez@email.com', '2023-11-10', 'Active', 33),
('Nathan', 'Roberts', '1996-07-08', '3000 Final Boss Blvd', 'Long Beach', 'CA', '90802', '562-555-1034', 'nathan.roberts@email.com', '2023-11-20', 'Active', 34),
('Victoria', 'Turner', '1992-10-15', '3100 Health Bar Road', 'Kansas City', 'MO', '64102', '816-555-1035', 'victoria.turner@email.com', '2023-12-01', 'Active', 35),
('Justin', 'Phillips', '2001-01-29', '3200 Mana Pool Drive', 'Mesa', 'AZ', '85202', '480-555-1036', 'justin.phillips@email.com', '2023-12-10', 'Active', 36),
('Hannah', 'Evans', '1998-05-17', '3300 Side Quest St', 'Omaha', 'NE', '68102', '402-555-1037', 'hannah.evans@email.com', '2023-12-20', 'Active', 37),
('Alex', 'Edwards', '1995-08-22', '3400 Achievement Ave', 'Colorado Springs', 'CO', '80902', '719-555-1038', 'alex.edwards@email.com', '2024-01-05', 'Active', 38),
('Olivia', 'Collins', '2002-02-14', '3500 Trophy Lane', 'Raleigh', 'NC', '27602', '984-555-1039', 'olivia.collins@email.com', '2024-01-15', 'Active', 39),
('Ethan', 'Stewart', '1997-11-07', '3600 XP Road', 'Virginia Beach', 'VA', '23452', '757-555-1040', 'ethan.stewart@email.com', '2024-01-25', 'Active', 40);


# GENRE (50 records)

INSERT INTO Genre (Name, Description) VALUES
('Action', 'Fast-paced games focused on combat and reflexes'),
('Role-Playing', 'Games where players develop characters in fictional worlds'),
('Sports', 'Simulation of real-world sports activities'),
('Strategy', 'Games requiring tactical and strategic thinking'),
('Adventure', 'Exploration and puzzle-solving focused games'),
('Fighting', 'One-on-one or team combat games'),
('Simulation', 'Real-world activity simulation games'),
('Horror', 'Scary and suspense-driven games'),
('Racing', 'Vehicle racing and driving games'),
('Puzzle', 'Logic and problem-solving games'),
('Shooter', 'First or third person shooting games'),
('Platform', 'Character jumping and running through levels'),
('Card Game', 'Digital trading card games'),
('Multiplayer Online', 'Online battle and cooperative games'),
('Arcade', 'Classic arcade-style games'),
('Stealth', 'Games focused on avoiding detection'),
('Survival', 'Resource gathering and survival mechanics'),
('Battle Royale', 'Last player standing competitive games'),
('Music Rhythm', 'Rhythm and music-based gameplay'),
('Educational', 'Learning through gameplay'),
('Open World', 'Large explorable game environments'),
('Sandbox', 'Creative freedom and building games'),
('Tower Defense', 'Strategic base defense games'),
('Roguelike', 'Procedurally generated dungeon crawlers'),
('Metroidvania', 'Exploration based side scrollers'),
('Visual Novel', 'Story driven interactive fiction'),
('Point and Click', 'Mouse driven adventure games'),
('Turn Based', 'Alternating player turn strategy'),
('Real Time Strategy', 'Live strategy and resource management'),
('MOBA', 'Multiplayer online battle arena games'),
('Party', 'Casual fun for groups of players'),
('Sports Management', 'Team managing simulation games'),
('Hack and Slash', 'Combo-heavy melee action games'),
('Farming Sim', 'Agricultural and life simulation games'),
('Dating Sim', 'Relationship building simulation games'),
('Idle', 'Incremental passive progression games'),
('Tabletop RPG', 'Digital adaptations of tabletop games'),
('Beat Em Up', 'Side scrolling brawler games'),
('Shoot Em Up', 'Classic vertical or horizontal shooters'),
('Text Adventure', 'Story told through text commands'),
('Soulslike', 'Difficult action RPG with punishing combat'),
('Tactical RPG', 'Strategy combined with RPG elements'),
('Sports Fighting', 'Contact sport competition games'),
('Hunting', 'Animal tracking and hunting simulation'),
('Flight Sim', 'Aircraft piloting simulation games'),
('Naval', 'Ship and naval combat games'),
('Zombie', 'Zombie survival and combat games'),
('Western', 'Wild west themed games'),
('Sci-Fi', 'Science fiction universe games'),
('Fantasy', 'Magic and mythical creature games');

# PLATFORM (50 records)

INSERT INTO Platform (Name, Manufacturer) VALUES
('PlayStation 5', 'Sony'),
('Xbox Series X', 'Microsoft'),
('Nintendo Switch', 'Nintendo'),
('PC', 'Various'),
('PlayStation 4', 'Sony'),
('Xbox One', 'Microsoft'),
('Nintendo Switch Lite', 'Nintendo'),
('Steam Deck', 'Valve'),
('PlayStation 3', 'Sony'),
('Xbox 360', 'Microsoft'),
('iOS', 'Apple'),
('Android', 'Google'),
('Oculus Quest 2', 'Meta'),
('PlayStation VR', 'Sony'),
('Arcade Cabinet', 'Various'),
('PlayStation VR2', 'Sony'),
('Xbox Series S', 'Microsoft'),
('Nintendo 3DS', 'Nintendo'),
('PlayStation Vita', 'Sony'),
('Nintendo Wii U', 'Nintendo'),
('Xbox Game Pass Cloud', 'Microsoft'),
('Amazon Luna', 'Amazon'),
('Google Stadia', 'Google'),
('NVIDIA Shield', 'NVIDIA'),
('Atari VCS', 'Atari'),
('PlayStation Portable', 'Sony'),
('Game Boy Advance', 'Nintendo'),
('Nintendo DS', 'Nintendo'),
('Sega Genesis Mini', 'Sega'),
('Neo Geo Mini', 'SNK'),
('Raspberry Pi', 'Raspberry Pi Foundation'),
('Mac', 'Apple'),
('Linux', 'Various'),
('PlayStation Now', 'Sony'),
('Xbox Cloud Gaming', 'Microsoft'),
('Nintendo Switch OLED', 'Nintendo'),
('Meta Quest 3', 'Meta'),
('PlayStation 2', 'Sony'),
('Sega Dreamcast', 'Sega'),
('Nintendo 64', 'Nintendo'),
('Super Nintendo', 'Nintendo'),
('Commodore 64', 'Commodore'),
('Ouya', 'Ouya Inc'),
('PSVR2', 'Sony'),
('HTC Vive', 'HTC'),
('Valve Index', 'Valve'),
('GeForce Now', 'NVIDIA'),
('Xbox One S', 'Microsoft'),
('PlayStation 4 Pro', 'Sony'),
('Nintendo GameCube', 'Nintendo');

# BOOKING_TYPE (10 records) cause there are not 50 different types of booking for card games

INSERT INTO Booking_Type (Type_Name, Description) VALUES
('Pokemon Trading Card', 'Official Pokemon TCG tournament table booking'),
('One Piece Card Game', 'One Piece TCG competitive play table'),
('Magic The Gathering', 'MTG standard and draft format tables'),
('Yu-Gi-Oh', 'Yu-Gi-Oh dueling table booking'),
('Digimon Card Game', 'Digimon TCG tournament tables'),
('Dragon Ball Super Card Game', 'DBS Card Game competitive tables'),
('Flesh and Blood', 'Flesh and Blood TCG tables'),
('Lorcana', 'Disney Lorcana card game tables'),
('Weiss Schwarz', 'Weiss Schwarz anime card game tables'),
('Vanguard', 'Cardfight Vanguard table booking');


# GAME (50 records)

INSERT INTO Game (Title, Genre_ID, Platform_ID, Release_Date, Age_Rating, Price, Developer, Publisher, Description) VALUES
('Elden Ring', 2, 1, '2022-02-25', 'M', 59.99, 'FromSoftware', 'Bandai Namco', 'Open world action RPG set in the Lands Between'),
('God of War Ragnarok', 1, 1, '2022-11-09', 'M', 69.99, 'Santa Monica Studio', 'Sony Interactive', 'Kratos and Atreus journey through Norse realms'),
('The Legend of Zelda Tears of the Kingdom', 5, 3, '2023-05-12', 'E10+', 69.99, 'Nintendo EPD', 'Nintendo', 'Open world adventure in Hyrule'),
('FIFA 24', 3, 1, '2023-09-29', 'E', 59.99, 'EA Sports', 'Electronic Arts', 'Official football simulation game'),
('Call of Duty Modern Warfare III', 11, 2, '2023-11-10', 'M', 69.99, 'Sledgehammer Games', 'Activision', 'First person military shooter'),
('Street Fighter 6', 6, 1, '2023-06-02', 'T', 59.99, 'Capcom', 'Capcom', 'Classic fighting game with new mechanics'),
('Hogwarts Legacy', 2, 4, '2023-02-10', 'T', 59.99, 'Avalanche Software', 'Warner Bros', 'Open world RPG in the Harry Potter universe'),
('Spider-Man 2', 1, 1, '2023-10-20', 'T', 69.99, 'Insomniac Games', 'Sony Interactive', 'Play as Peter Parker and Miles Morales'),
('Starfield', 2, 2, '2023-09-06', 'M', 69.99, 'Bethesda Game Studios', 'Bethesda Softworks', 'Space exploration RPG'),
('Mario Kart 8 Deluxe', 9, 3, '2017-04-28', 'E', 59.99, 'Nintendo EAD', 'Nintendo', 'Classic kart racing with Mario characters'),
('Resident Evil 4 Remake', 8, 1, '2023-03-24', 'M', 59.99, 'Capcom', 'Capcom', 'Remake of the classic survival horror game'),
('Forza Horizon 5', 9, 2, '2021-11-09', 'E', 59.99, 'Playground Games', 'Xbox Game Studios', 'Open world racing in Mexico'),
('Animal Crossing New Horizons', 7, 3, '2020-03-20', 'E', 59.99, 'Nintendo EPD', 'Nintendo', 'Life simulation on a deserted island'),
('Baldurs Gate 3', 2, 4, '2023-08-03', 'M', 59.99, 'Larian Studios', 'Larian Studios', 'Epic fantasy RPG based on D&D'),
('Mortal Kombat 1', 6, 1, '2023-09-19', 'M', 69.99, 'NetherRealm Studios', 'Warner Bros', 'Brutal fighting game reboot'),
('Gran Turismo 7', 9, 1, '2022-03-04', 'E', 69.99, 'Polyphony Digital', 'Sony Interactive', 'Realistic racing simulation'),
('Halo Infinite', 11, 2, '2021-12-08', 'T', 59.99, '343 Industries', 'Xbox Game Studios', 'Master Chief returns in open world Halo'),
('Minecraft', 7, 3, '2011-11-18', 'E10+', 29.99, 'Mojang Studios', 'Microsoft', 'Sandbox building and survival game'),
('Among Us', 14, 4, '2018-06-15', 'E10+', 4.99, 'InnerSloth', 'InnerSloth', 'Social deduction multiplayer game'),
('Cyberpunk 2077', 2, 4, '2020-12-10', 'M', 49.99, 'CD Projekt Red', 'CD Projekt', 'Open world futuristic RPG'),
('Tekken 8', 6, 1, '2024-01-26', 'T', 69.99, 'Bandai Namco', 'Bandai Namco', 'Next generation 3D fighting game'),
('Dead Space Remake', 8, 1, '2023-01-27', 'M', 59.99, 'Motive Studio', 'Electronic Arts', 'Sci-fi survival horror remake'),
('NBA 2K24', 3, 1, '2023-09-08', 'E', 69.99, 'Visual Concepts', '2K Sports', 'Basketball simulation game'),
('Diablo IV', 2, 4, '2023-06-06', 'M', 69.99, 'Blizzard Entertainment', 'Activision Blizzard', 'Dark action RPG'),
('The Last of Us Part I', 5, 1, '2022-09-02', 'M', 69.99, 'Naughty Dog', 'Sony Interactive', 'Remake of the post-apocalyptic masterpiece'),
('Super Smash Bros Ultimate', 6, 3, '2018-12-07', 'E10+', 59.99, 'Sora Ltd', 'Nintendo', 'Ultimate crossover fighting game'),
('Assassins Creed Mirage', 5, 1, '2023-10-05', 'M', 49.99, 'Ubisoft Bordeaux', 'Ubisoft', 'Return to roots stealth action game'),
('Final Fantasy XVI', 2, 1, '2023-06-22', 'M', 69.99, 'Square Enix', 'Square Enix', 'Action RPG in the Final Fantasy universe'),
('Splatoon 3', 11, 3, '2022-09-09', 'E10+', 59.99, 'Nintendo EPD', 'Nintendo', 'Colorful ink-based shooter'),
('Returnal', 11, 1, '2021-04-30', 'T', 59.99, 'Housemarque', 'Sony Interactive', 'Roguelike third person shooter'),
('Lies of P', 41, 1, '2023-09-19', 'M', 59.99, 'Round8 Studio', 'Neowiz', 'Dark soulslike based on Pinocchio'),
('Armored Core VI', 1, 1, '2023-08-25', 'T', 59.99, 'FromSoftware', 'Bandai Namco', 'Mech combat action game'),
('Alan Wake 2', 8, 1, '2023-10-27', 'M', 59.99, 'Remedy Entertainment', 'Epic Games', 'Psychological horror thriller'),
('Dave the Diver', 7, 4, '2023-06-28', 'T', 19.99, 'Mintrocket', 'Nexon', 'Underwater adventure and restaurant management'),
('Sea of Stars', 28, 4, '2023-08-29', 'E10+', 34.99, 'Sabotage Studio', 'Sabotage Studio', 'Turn based RPG inspired by classic JRPGs'),
('Pikmin 4', 5, 3, '2023-07-21', 'E', 59.99, 'Nintendo EPD', 'Nintendo', 'Real time strategy adventure game'),
('Remnant II', 11, 1, '2023-07-25', 'M', 49.99, 'Gunfire Games', 'Gearbox Publishing', 'Soulslike third person shooter'),
('Hi-Fi Rush', 1, 2, '2023-01-25', 'T', 29.99, 'Tango Gameworks', 'Bethesda Softworks', 'Rhythm action game'),
('Ghostrunner 2', 16, 1, '2023-10-26', 'M', 49.99, 'One More Level', '505 Games', 'Cyberpunk ninja action game'),
('Octopath Traveler II', 28, 4, '2023-02-24', 'T', 59.99, 'Square Enix', 'Square Enix', 'HD-2D turn based JRPG'),
('Wo Long Fallen Dynasty', 1, 1, '2023-03-03', 'M', 59.99, 'Team Ninja', 'Koei Tecmo', 'Soulslike set in ancient China'),
('Forspoken', 2, 1, '2023-01-24', 'T', 49.99, 'Luminous Productions', 'Square Enix', 'Open world magic action RPG'),
('Dead Island 2', 47, 1, '2023-04-21', 'M', 59.99, 'Dambuster Studios', 'Deep Silver', 'Zombie slaying action RPG'),
('Redfall', 47, 2, '2023-05-02', 'M', 69.99, 'Arkane Austin', 'Bethesda Softworks', 'Open world vampire shooter'),
('Exoprimal', 1, 1, '2023-07-14', 'T', 59.99, 'Capcom', 'Capcom', 'Futuristic dinosaur action game'),
('Eternights', 2, 1, '2023-09-12', 'T', 29.99, 'Studio Sai', 'Studio Sai', 'Action RPG with dating sim elements'),
('Cocoon', 10, 4, '2023-09-29', 'E', 24.99, 'Geometric Interactive', 'Annapurna Interactive', 'Mind bending puzzle adventure'),
('Dredge', 8, 4, '2023-03-30', 'T', 24.99, 'Black Salt Games', 'Team17', 'Fishing and eldritch horror game'),
('Pizza Tower', 12, 4, '2023-01-26', 'E10+', 19.99, 'Tour De Pizza', 'Tour De Pizza', 'Fast paced wario inspired platformer'),
('Venba', 26, 4, '2023-07-11', 'E', 14.99, 'Visai Games', 'Visai Games', 'Narrative cooking game about culture and family');


# INVENTORY (50 records, one per game)

INSERT INTO Inventory (Stock_Quantity, Reorder_Level, Last_Restocked_Date, Staff_ID, Game_ID) VALUES
(45, 10, '2024-03-01', 1, 1),(30, 10, '2024-03-02', 2, 2),(60, 15, '2024-03-01', 3, 3),
(25, 10, '2024-02-28', 4, 4),(40, 10, '2024-03-03', 5, 5),(35, 10, '2024-03-01', 6, 6),
(50, 15, '2024-03-02', 7, 7),(20, 10, '2024-03-04', 8, 8),(38, 10, '2024-03-01', 9, 9),
(75, 20, '2024-03-02', 10, 10),(28, 10, '2024-03-03', 1, 11),(42, 10, '2024-03-01', 2, 12),
(90, 20, '2024-02-25', 3, 13),(33, 10, '2024-03-04', 4, 14),(22, 10, '2024-03-02', 5, 15),
(18, 10, '2024-03-01', 6, 16),(55, 15, '2024-03-03', 7, 17),(120, 25, '2024-02-20', 8, 18),
(200, 30, '2024-03-01', 9, 19),(47, 10, '2024-03-02', 10, 20),(15, 10, '2024-03-04', 1, 21),
(29, 10, '2024-03-01', 2, 22),(36, 10, '2024-03-02', 3, 23),(44, 10, '2024-03-03', 4, 24),
(31, 10, '2024-03-01', 5, 25),(68, 15, '2024-02-28', 6, 26),(24, 10, '2024-03-02', 7, 27),
(19, 10, '2024-03-03', 8, 28),(82, 20, '2024-03-01', 9, 29),(26, 10, '2024-03-04', 10, 30),
(37, 10, '2024-03-01', 1, 31),(43, 10, '2024-03-02', 2, 32),(58, 15, '2024-03-03', 3, 33),
(14, 10, '2024-03-04', 4, 34),(72, 20, '2024-03-01', 5, 35),(49, 10, '2024-03-02', 6, 36),
(21, 10, '2024-03-03', 7, 37),(63, 15, '2024-03-04', 8, 38),(17, 10, '2024-03-01', 9, 39),
(85, 20, '2024-03-02', 10, 40),(32, 10, '2024-03-03', 1, 41),(56, 15, '2024-03-04', 2, 42),
(27, 10, '2024-03-01', 3, 43),(39, 10, '2024-03-02', 4, 44),(16, 10, '2024-03-03', 5, 45),
(94, 20, '2024-03-04', 6, 46),(23, 10, '2024-03-01', 7, 47),(77, 20, '2024-03-02', 8, 48),
(41, 10, '2024-03-03', 9, 49),(53, 15, '2024-03-04', 10, 50);


# CART (50 records)
INSERT INTO Cart (Customer_ID, Created_At, Update_At) VALUES
(1,'2024-03-01 10:00:00','2024-03-01 10:30:00'),(2,'2024-03-01 11:00:00','2024-03-01 11:30:00'),
(3,'2024-03-01 12:00:00','2024-03-01 12:30:00'),(4,'2024-03-01 13:00:00','2024-03-01 13:30:00'),
(5,'2024-03-02 10:00:00','2024-03-02 10:30:00'),(6,'2024-03-02 11:00:00','2024-03-02 11:30:00'),
(7,'2024-03-02 12:00:00','2024-03-02 12:30:00'),(8,'2024-03-02 13:00:00','2024-03-02 13:30:00'),
(9,'2024-03-03 10:00:00','2024-03-03 10:30:00'),(10,'2024-03-03 11:00:00','2024-03-03 11:30:00'),
(11,'2024-03-03 12:00:00','2024-03-03 12:30:00'),(12,'2024-03-03 13:00:00','2024-03-03 13:30:00'),
(13,'2024-03-04 10:00:00','2024-03-04 10:30:00'),(14,'2024-03-04 11:00:00','2024-03-04 11:30:00'),
(15,'2024-03-04 12:00:00','2024-03-04 12:30:00'),(16,'2024-03-04 13:00:00','2024-03-04 13:30:00'),
(17,'2024-03-05 10:00:00','2024-03-05 10:30:00'),(18,'2024-03-05 11:00:00','2024-03-05 11:30:00'),
(19,'2024-03-05 12:00:00','2024-03-05 12:30:00'),(20,'2024-03-05 13:00:00','2024-03-05 13:30:00'),
(21,'2024-03-06 10:00:00','2024-03-06 10:30:00'),(22,'2024-03-06 11:00:00','2024-03-06 11:30:00'),
(23,'2024-03-06 12:00:00','2024-03-06 12:30:00'),(24,'2024-03-06 13:00:00','2024-03-06 13:30:00'),
(25,'2024-03-07 10:00:00','2024-03-07 10:30:00'),(26,'2024-03-07 11:00:00','2024-03-07 11:30:00'),
(27,'2024-03-07 12:00:00','2024-03-07 12:30:00'),(28,'2024-03-07 13:00:00','2024-03-07 13:30:00'),
(29,'2024-03-08 10:00:00','2024-03-08 10:30:00'),(30,'2024-03-08 11:00:00','2024-03-08 11:30:00'),
(31,'2024-03-08 12:00:00','2024-03-08 12:30:00'),(32,'2024-03-08 13:00:00','2024-03-08 13:30:00'),
(33,'2024-03-09 10:00:00','2024-03-09 10:30:00'),(34,'2024-03-09 11:00:00','2024-03-09 11:30:00'),
(35,'2024-03-09 12:00:00','2024-03-09 12:30:00'),(36,'2024-03-09 13:00:00','2024-03-09 13:30:00'),
(37,'2024-03-10 10:00:00','2024-03-10 10:30:00'),(38,'2024-03-10 11:00:00','2024-03-10 11:30:00'),
(39,'2024-03-10 12:00:00','2024-03-10 12:30:00'),(40,'2024-03-10 13:00:00','2024-03-10 13:30:00'),
(1,'2024-03-11 10:00:00','2024-03-11 10:30:00'),(2,'2024-03-11 11:00:00','2024-03-11 11:30:00'),
(3,'2024-03-11 12:00:00','2024-03-11 12:30:00'),(4,'2024-03-11 13:00:00','2024-03-11 13:30:00'),
(5,'2024-03-12 10:00:00','2024-03-12 10:30:00'),(6,'2024-03-12 11:00:00','2024-03-12 11:30:00'),
(7,'2024-03-12 12:00:00','2024-03-12 12:30:00'),(8,'2024-03-12 13:00:00','2024-03-12 13:30:00'),
(9,'2024-03-13 10:00:00','2024-03-13 10:30:00'),(10,'2024-03-13 11:00:00','2024-03-13 11:30:00');


# CART_ITEM (50 records)

INSERT INTO Cart_Item (Cart_ID, Game_ID, Quantity, Added_Date) VALUES
(1,1,1,'2024-03-01 10:15:00'),(1,2,1,'2024-03-01 10:20:00'),(2,3,1,'2024-03-01 11:15:00'),
(3,5,1,'2024-03-01 12:15:00'),(4,7,1,'2024-03-01 13:15:00'),(5,4,1,'2024-03-02 10:15:00'),
(5,6,1,'2024-03-02 10:20:00'),(6,8,1,'2024-03-02 11:15:00'),(7,9,1,'2024-03-02 12:15:00'),
(8,10,2,'2024-03-02 13:15:00'),(9,11,1,'2024-03-03 10:15:00'),(10,12,1,'2024-03-03 11:15:00'),
(11,13,1,'2024-03-03 12:15:00'),(12,14,1,'2024-03-03 13:15:00'),(13,15,1,'2024-03-04 10:15:00'),
(14,16,1,'2024-03-04 11:15:00'),(15,17,1,'2024-03-04 12:15:00'),(16,18,2,'2024-03-04 13:15:00'),
(17,19,1,'2024-03-05 10:15:00'),(18,20,1,'2024-03-05 11:15:00'),(19,21,1,'2024-03-05 12:15:00'),
(20,22,1,'2024-03-05 13:15:00'),(21,23,1,'2024-03-06 10:15:00'),(22,24,1,'2024-03-06 11:15:00'),
(23,25,1,'2024-03-06 12:15:00'),(24,26,1,'2024-03-06 13:15:00'),(25,27,1,'2024-03-07 10:15:00'),
(26,28,1,'2024-03-07 11:15:00'),(27,29,1,'2024-03-07 12:15:00'),(28,30,1,'2024-03-07 13:15:00'),
(29,31,1,'2024-03-08 10:15:00'),(30,32,1,'2024-03-08 11:15:00'),(31,33,1,'2024-03-08 12:15:00'),
(32,34,1,'2024-03-08 13:15:00'),(33,35,1,'2024-03-09 10:15:00'),(34,36,1,'2024-03-09 11:15:00'),
(35,37,1,'2024-03-09 12:15:00'),(36,38,1,'2024-03-09 13:15:00'),(37,39,1,'2024-03-10 10:15:00'),
(38,40,1,'2024-03-10 11:15:00'),(39,41,1,'2024-03-10 12:15:00'),(40,42,1,'2024-03-10 13:15:00'),
(41,1,2,'2024-03-11 10:15:00'),(42,3,1,'2024-03-11 11:15:00'),(43,5,1,'2024-03-11 12:15:00'),
(44,7,1,'2024-03-11 13:15:00'),(45,9,1,'2024-03-12 10:15:00'),(46,11,1,'2024-03-12 11:15:00'),
(47,13,1,'2024-03-12 12:15:00'),(48,15,1,'2024-03-12 13:15:00');


# WISHLIST (50 records)

INSERT INTO Wishlist (Customer_ID, Game_ID, Date) VALUES
(1,3,'2024-02-01'),(1,7,'2024-02-05'),(2,1,'2024-02-06'),(2,14,'2024-02-07'),
(3,8,'2024-02-08'),(3,20,'2024-02-09'),(4,2,'2024-02-10'),(4,15,'2024-02-11'),
(5,9,'2024-02-12'),(5,21,'2024-02-13'),(6,6,'2024-02-14'),(6,30,'2024-02-15'),
(7,11,'2024-02-16'),(7,25,'2024-02-17'),(8,16,'2024-02-18'),(8,33,'2024-02-19'),
(9,4,'2024-02-20'),(9,22,'2024-02-21'),(10,17,'2024-02-22'),(10,40,'2024-02-23'),
(11,13,'2024-02-24'),(11,28,'2024-02-25'),(12,19,'2024-02-26'),(12,35,'2024-02-27'),
(13,5,'2024-02-28'),(13,31,'2024-02-29'),(14,24,'2024-03-01'),(14,42,'2024-03-02'),
(15,10,'2024-03-03'),(15,38,'2024-03-04'),(16,26,'2024-03-05'),(16,44,'2024-03-06'),
(17,12,'2024-03-07'),(17,36,'2024-03-08'),(18,29,'2024-03-09'),(18,46,'2024-03-10'),
(19,18,'2024-03-11'),(19,43,'2024-03-12'),(20,23,'2024-03-13'),(20,48,'2024-03-14'),
(21,27,'2024-03-01'),(22,32,'2024-03-02'),(23,37,'2024-03-03'),(24,41,'2024-03-04'),
(25,45,'2024-03-05'),(26,49,'2024-03-06'),(27,50,'2024-03-07'),(28,47,'2024-03-08'),
(29,34,'2024-03-09'),(30,39,'2024-03-10');


# ORDER_TABLE (50 records)

INSERT INTO Order_table (Cart_ID, Order_Date, Total_Amount, Status, Customer_ID) VALUES
(1,'2024-03-01 11:00:00',129.98,'Completed',1),(2,'2024-03-01 12:00:00',69.99,'Completed',2),
(3,'2024-03-01 13:00:00',59.99,'Completed',3),(4,'2024-03-01 14:00:00',69.99,'Completed',4),
(5,'2024-03-02 11:00:00',119.98,'Completed',5),(6,'2024-03-02 12:00:00',69.99,'Completed',6),
(7,'2024-03-02 13:00:00',69.99,'Completed',7),(8,'2024-03-02 14:00:00',119.98,'Completed',8),
(9,'2024-03-03 11:00:00',59.99,'Completed',9),(10,'2024-03-03 12:00:00',59.99,'Completed',10),
(11,'2024-03-03 13:00:00',59.99,'Completed',11),(12,'2024-03-03 14:00:00',59.99,'Completed',12),
(13,'2024-03-04 11:00:00',69.99,'Completed',13),(14,'2024-03-04 12:00:00',69.99,'Completed',14),
(15,'2024-03-04 13:00:00',59.99,'Pending',15),(16,'2024-03-04 14:00:00',29.99,'Completed',16),
(17,'2024-03-05 11:00:00',4.99,'Completed',17),(18,'2024-03-05 12:00:00',49.99,'Completed',18),
(19,'2024-03-05 13:00:00',69.99,'Pending',19),(20,'2024-03-05 14:00:00',59.99,'Completed',20),
(21,'2024-03-06 11:00:00',69.99,'Completed',21),(22,'2024-03-06 12:00:00',69.99,'Completed',22),
(23,'2024-03-06 13:00:00',69.99,'Pending',23),(24,'2024-03-06 14:00:00',59.99,'Completed',24),
(25,'2024-03-07 11:00:00',49.99,'Completed',25),(26,'2024-03-07 12:00:00',69.99,'Completed',26),
(27,'2024-03-07 13:00:00',59.99,'Completed',27),(28,'2024-03-07 14:00:00',59.99,'Completed',28),
(29,'2024-03-08 11:00:00',59.99,'Completed',29),(30,'2024-03-08 12:00:00',69.99,'Completed',30),
(31,'2024-03-08 13:00:00',59.99,'Pending',31),(32,'2024-03-08 14:00:00',49.99,'Completed',32),
(33,'2024-03-09 11:00:00',59.99,'Completed',33),(34,'2024-03-09 12:00:00',69.99,'Completed',34),
(35,'2024-03-09 13:00:00',59.99,'Completed',35),(36,'2024-03-09 14:00:00',24.99,'Completed',36),
(37,'2024-03-10 11:00:00',59.99,'Completed',37),(38,'2024-03-10 12:00:00',29.99,'Pending',38),
(39,'2024-03-10 13:00:00',49.99,'Completed',39),(40,'2024-03-10 14:00:00',59.99,'Completed',40),
(41,'2024-03-11 11:00:00',119.98,'Completed',1),(42,'2024-03-11 12:00:00',69.99,'Completed',2),
(43,'2024-03-11 13:00:00',59.99,'Completed',3),(44,'2024-03-11 14:00:00',69.99,'Completed',4),
(45,'2024-03-12 11:00:00',69.99,'Completed',5),(46,'2024-03-12 12:00:00',59.99,'Completed',6),
(47,'2024-03-12 13:00:00',59.99,'Pending',7),(48,'2024-03-12 14:00:00',59.99,'Completed',8),
(49,'2024-03-13 11:00:00',59.99,'Completed',9),(50,'2024-03-13 12:00:00',69.99,'Completed',10);


# ORDER_ITEM (50 records)

INSERT INTO Order_Item (Order_ID, Game_ID, Quantity, Unit_Price) VALUES
(1,1,1,59.99),(1,2,1,69.99),(2,3,1,69.99),(3,5,1,59.99),(4,7,1,69.99),
(5,4,1,59.99),(5,6,1,59.99),(6,8,1,69.99),(7,9,1,69.99),(8,10,2,59.99),
(9,11,1,59.99),(10,12,1,59.99),(11,13,1,59.99),(12,14,1,59.99),(13,15,1,69.99),
(14,16,1,69.99),(15,17,1,59.99),(16,18,1,29.99),(17,19,1,4.99),(18,20,1,49.99),
(19,21,1,69.99),(20,22,1,59.99),(21,23,1,69.99),(22,24,1,69.99),(23,25,1,69.99),
(24,26,1,59.99),(25,27,1,49.99),(26,28,1,69.99),(27,29,1,59.99),(28,30,1,59.99),
(29,31,1,59.99),(30,32,1,69.99),(31,33,1,59.99),(32,34,1,49.99),(33,35,1,59.99),
(34,36,1,69.99),(35,37,1,59.99),(36,38,1,24.99),(37,39,1,59.99),(38,40,1,29.99),
(39,41,1,49.99),(40,42,1,59.99),(41,1,2,59.99),(42,3,1,69.99),(43,5,1,59.99),
(44,7,1,69.99),(45,9,1,69.99),(46,11,1,59.99),(47,13,1,59.99),(48,15,1,59.99);


# TRANSACTION (50 records)

INSERT INTO Transaction (Order_ID, Amount, Date, Payment_Method, Payment_Status) VALUES
(1,129.98,'2024-03-01 11:05:00','Credit Card','Completed'),(2,69.99,'2024-03-01 12:05:00','PayPal','Completed'),
(3,59.99,'2024-03-01 13:05:00','Debit Card','Completed'),(4,69.99,'2024-03-01 14:05:00','Credit Card','Completed'),
(5,119.98,'2024-03-02 11:05:00','Credit Card','Completed'),(6,69.99,'2024-03-02 12:05:00','PayPal','Completed'),
(7,69.99,'2024-03-02 13:05:00','Debit Card','Completed'),(8,119.98,'2024-03-02 14:05:00','Credit Card','Completed'),
(9,59.99,'2024-03-03 11:05:00','Gift Card','Completed'),(10,59.99,'2024-03-03 12:05:00','Credit Card','Completed'),
(11,59.99,'2024-03-03 13:05:00','PayPal','Completed'),(12,59.99,'2024-03-03 14:05:00','Debit Card','Completed'),
(13,69.99,'2024-03-04 11:05:00','Credit Card','Completed'),(14,69.99,'2024-03-04 12:05:00','PayPal','Completed'),
(15,59.99,'2024-03-04 13:05:00','Credit Card','Pending'),(16,29.99,'2024-03-04 14:05:00','Gift Card','Completed'),
(17,4.99,'2024-03-05 11:05:00','Credit Card','Completed'),(18,49.99,'2024-03-05 12:05:00','Debit Card','Completed'),
(19,69.99,'2024-03-05 13:05:00','Credit Card','Pending'),(20,59.99,'2024-03-05 14:05:00','PayPal','Completed'),
(21,69.99,'2024-03-06 11:05:00','Credit Card','Completed'),(22,69.99,'2024-03-06 12:05:00','Debit Card','Completed'),
(23,69.99,'2024-03-06 13:05:00','Credit Card','Pending'),(24,59.99,'2024-03-06 14:05:00','PayPal','Completed'),
(25,49.99,'2024-03-07 11:05:00','Gift Card','Completed'),(26,69.99,'2024-03-07 12:05:00','Credit Card','Completed'),
(27,59.99,'2024-03-07 13:05:00','Debit Card','Completed'),(28,59.99,'2024-03-07 14:05:00','Credit Card','Completed'),
(29,59.99,'2024-03-08 11:05:00','PayPal','Completed'),(30,69.99,'2024-03-08 12:05:00','Credit Card','Completed'),
(31,59.99,'2024-03-08 13:05:00','Debit Card','Pending'),(32,49.99,'2024-03-08 14:05:00','Credit Card','Completed'),
(33,59.99,'2024-03-09 11:05:00','PayPal','Completed'),(34,69.99,'2024-03-09 12:05:00','Gift Card','Completed'),
(35,59.99,'2024-03-09 13:05:00','Credit Card','Completed'),(36,24.99,'2024-03-09 14:05:00','Debit Card','Completed'),
(37,59.99,'2024-03-10 11:05:00','Credit Card','Completed'),(38,29.99,'2024-03-10 12:05:00','PayPal','Pending'),
(39,49.99,'2024-03-10 13:05:00','Credit Card','Completed'),(40,59.99,'2024-03-10 14:05:00','Debit Card','Completed'),
(41,119.98,'2024-03-11 11:05:00','Credit Card','Completed'),(42,69.99,'2024-03-11 12:05:00','PayPal','Completed'),
(43,59.99,'2024-03-11 13:05:00','Gift Card','Completed'),(44,69.99,'2024-03-11 14:05:00','Credit Card','Completed'),
(45,69.99,'2024-03-12 11:05:00','Debit Card','Completed'),(46,59.99,'2024-03-12 12:05:00','Credit Card','Completed'),
(47,59.99,'2024-03-12 13:05:00','PayPal','Pending'),(48,59.99,'2024-03-12 14:05:00','Credit Card','Completed'),
(49,59.99,'2024-03-13 11:05:00','Debit Card','Completed'),(50,69.99,'2024-03-13 12:05:00','Credit Card','Completed');

# TABLE_BOOKING (50 records)

INSERT INTO Table_Booking (Team_Name, Booking_Date, Fee, Status, Approved_By, Booking_Type_ID, Customer_ID) VALUES
('Dragon Masters', '2024-04-01', 25.00, 'Approved', 1, 1, 1),
('Pikachu Warriors', '2024-04-01', 25.00, 'Approved', 1, 1, 2),
('Straw Hat Crew', '2024-04-02', 30.00, 'Approved', 2, 2, 3),
('Marine Hunters', '2024-04-02', 30.00, 'Pending', NULL, 2, 4),
('Black Lotus Guild', '2024-04-03', 20.00, 'Approved', 3, 3, 5),
('Mana Storm', '2024-04-03', 20.00, 'Approved', 3, 3, 6),
('Shadow Duelists', '2024-04-04', 25.00, 'Approved', 4, 4, 7),
('Blue Eyes Team', '2024-04-04', 25.00, 'Pending', NULL, 4, 8),
('Digi Evolution', '2024-04-05', 20.00, 'Approved', 5, 5, 9),
('Agumon Squad', '2024-04-05', 20.00, 'Approved', 5, 5, 10),
('Saiyan Warriors', '2024-04-06', 25.00, 'Approved', 1, 6, 11),
('Frieza Force', '2024-04-06', 25.00, 'Pending', NULL, 6, 12),
('Metalbane Heroes', '2024-04-07', 30.00, 'Approved', 2, 7, 13),
('Runeblade Legends', '2024-04-07', 30.00, 'Approved', 2, 7, 14),
('Enchanted Kingdom', '2024-04-08', 20.00, 'Approved', 3, 8, 15),
('Dreamlight Chasers', '2024-04-08', 20.00, 'Pending', NULL, 8, 16),
('Blaster Phoenix', '2024-04-09', 25.00, 'Approved', 4, 9, 17),
('Chaos Bruin', '2024-04-09', 25.00, 'Approved', 4, 9, 18),
('Royal Paladins', '2024-04-10', 20.00, 'Approved', 5, 10, 19),
('Shadow Paladins', '2024-04-10', 20.00, 'Pending', NULL, 10, 20),
('Elite Trainers', '2024-04-11', 25.00, 'Approved', 1, 1, 21),
('Charizard Club', '2024-04-11', 25.00, 'Approved', 1, 1, 22),
('Grand Line Pirates', '2024-04-12', 30.00, 'Pending', NULL, 2, 23),
('Cipher Pol Nine', '2024-04-12', 30.00, 'Approved', 2, 2, 24),
('Storm Chasers MTG', '2024-04-13', 20.00, 'Approved', 3, 3, 25),
('Bolt Strike MTG', '2024-04-13', 20.00, 'Approved', 3, 3, 26),
('Dark Magician Crew', '2024-04-14', 25.00, 'Pending', NULL, 4, 27),
('Exodia Seekers', '2024-04-14', 25.00, 'Approved', 4, 4, 28),
('Wargreymon Team', '2024-04-15', 20.00, 'Approved', 5, 5, 29),
('Omegamon Force', '2024-04-15', 20.00, 'Approved', 5, 5, 30),
('Raichu Rangers', '2024-04-16', 25.00, 'Approved', 6, 1, 31),
('Eevee Evolution', '2024-04-16', 25.00, 'Pending', NULL, 1, 32),
('Whitebeard Pirates', '2024-04-17', 30.00, 'Approved', 7, 2, 33),
('Heart Pirates', '2024-04-17', 30.00, 'Approved', 7, 2, 34),
('Grixis Control', '2024-04-18', 20.00, 'Approved', 8, 3, 35),
('Naya Zoo', '2024-04-18', 20.00, 'Pending', NULL, 3, 36),
('Red Eyes Dragons', '2024-04-19', 25.00, 'Approved', 9, 4, 37),
('Blackwing Army', '2024-04-19', 25.00, 'Approved', 9, 4, 38),
('Garurumon Pack', '2024-04-20', 20.00, 'Approved', 10, 5, 39),
('MetalGarurumon', '2024-04-20', 20.00, 'Pending', NULL, 5, 40),
('Bardock Legacy', '2024-04-21', 25.00, 'Approved', 1, 6, 1),
('Vegeta Pride', '2024-04-21', 25.00, 'Approved', 2, 6, 2),
('Prism Defenders', '2024-04-22', 30.00, 'Approved', 3, 7, 3),
('Iron Knights', '2024-04-22', 30.00, 'Pending', NULL, 7, 4),
('Maleficent Guard', '2024-04-23', 20.00, 'Approved', 4, 8, 5),
('Simba Pride', '2024-04-23', 20.00, 'Approved', 5, 8, 6),
('Narukami Riders', '2024-04-24', 25.00, 'Approved', 6, 9, 7),
('Kagero Flame', '2024-04-24', 25.00, 'Pending', NULL, 9, 8),
('Nova Grappler', '2024-04-25', 20.00, 'Approved', 7, 10, 9),
('Link Joker', '2024-04-25', 20.00, 'Approved', 8, 10, 10);


# FINANCIAL_REPORT (50 records)

INSERT INTO Financial_Report (Net_Profit, Staff_ID, Report_Type, Start_Date, End_Date, Total_Revenue, Total_Expense) VALUES
(15000.00,1,'Monthly','2023-01-01','2023-01-31',25000.00,10000.00),
(18000.00,2,'Monthly','2023-02-01','2023-02-28',28000.00,10000.00),
(22000.00,3,'Monthly','2023-03-01','2023-03-31',34000.00,12000.00),
(19500.00,4,'Monthly','2023-04-01','2023-04-30',31000.00,11500.00),
(25000.00,5,'Monthly','2023-05-01','2023-05-31',38000.00,13000.00),
(21000.00,6,'Monthly','2023-06-01','2023-06-30',33000.00,12000.00),
(28000.00,7,'Monthly','2023-07-01','2023-07-31',42000.00,14000.00),
(24000.00,8,'Monthly','2023-08-01','2023-08-31',37000.00,13000.00),
(31000.00,9,'Monthly','2023-09-01','2023-09-30',46000.00,15000.00),
(35000.00,10,'Monthly','2023-10-01','2023-10-31',51000.00,16000.00),
(42000.00,1,'Monthly','2023-11-01','2023-11-30',60000.00,18000.00),
(55000.00,2,'Monthly','2023-12-01','2023-12-31',75000.00,20000.00),
(18000.00,3,'Monthly','2024-01-01','2024-01-31',29000.00,11000.00),
(21000.00,4,'Monthly','2024-02-01','2024-02-29',33000.00,12000.00),
(26000.00,5,'Monthly','2024-03-01','2024-03-31',40000.00,14000.00),
(280000.00,6,'Annual','2023-01-01','2023-12-31',500000.00,220000.00),
(310000.00,7,'Annual','2022-01-01','2022-12-31',530000.00,220000.00),
(32000.00,8,'Quarterly','2023-01-01','2023-03-31',87000.00,55000.00),
(78000.00,9,'Quarterly','2023-07-01','2023-09-30',121000.00,43000.00),
(95000.00,10,'Quarterly','2023-10-01','2023-12-31',156000.00,61000.00),
(41000.00,1,'Quarterly','2023-04-01','2023-06-30',102000.00,61000.00),
(65000.00,2,'Quarterly','2024-01-01','2024-03-31',102000.00,37000.00),
(14000.00,3,'Monthly','2023-03-01','2023-03-31',24000.00,10000.00),
(17000.00,4,'Monthly','2023-05-01','2023-05-31',28000.00,11000.00),
(23000.00,5,'Monthly','2023-07-01','2023-07-31',36000.00,13000.00),
(29000.00,6,'Monthly','2023-09-01','2023-09-30',44000.00,15000.00),
(38000.00,7,'Monthly','2023-11-01','2023-11-30',56000.00,18000.00),
(12000.00,8,'Monthly','2023-01-01','2023-01-31',22000.00,10000.00),
(16000.00,9,'Monthly','2023-02-01','2023-02-28',26000.00,10000.00),
(20000.00,10,'Monthly','2023-04-01','2023-04-30',32000.00,12000.00),
(27000.00,1,'Monthly','2023-06-01','2023-06-30',41000.00,14000.00),
(33000.00,2,'Monthly','2023-08-01','2023-08-31',49000.00,16000.00),
(39000.00,3,'Monthly','2023-10-01','2023-10-31',57000.00,18000.00),
(48000.00,4,'Monthly','2023-12-01','2023-12-31',68000.00,20000.00),
(9800.00,5,'Monthly','2022-01-01','2022-01-31',19800.00,10000.00),
(11500.00,6,'Monthly','2022-02-01','2022-02-28',21500.00,10000.00),
(13200.00,7,'Monthly','2022-03-01','2022-03-31',23200.00,10000.00),
(15800.00,8,'Monthly','2022-04-01','2022-04-30',25800.00,10000.00),
(18400.00,9,'Monthly','2022-05-01','2022-05-31',28400.00,10000.00),
(21600.00,10,'Monthly','2022-06-01','2022-06-30',31600.00,10000.00),
(24800.00,1,'Monthly','2022-07-01','2022-07-31',34800.00,10000.00),
(28200.00,2,'Monthly','2022-08-01','2022-08-31',38200.00,10000.00),
(31600.00,3,'Monthly','2022-09-01','2022-09-30',41600.00,10000.00),
(35100.00,4,'Monthly','2022-10-01','2022-10-31',45100.00,10000.00),
(40200.00,5,'Monthly','2022-11-01','2022-11-30',50200.00,10000.00),
(52300.00,6,'Monthly','2022-12-01','2022-12-31',62300.00,10000.00),
(73000.00,7,'Quarterly','2022-01-01','2022-03-31',103000.00,30000.00),
(89000.00,8,'Quarterly','2022-04-01','2022-06-30',119000.00,30000.00),
(108000.00,9,'Quarterly','2022-07-01','2022-09-30',138000.00,30000.00),
(128000.00,10,'Quarterly','2022-10-01','2022-12-31',158000.00,30000.00);


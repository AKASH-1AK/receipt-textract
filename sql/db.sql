CREATE DATABASE receipt_db;
USE receipt_db;

CREATE TABLE ride_receipts (
    customer_name varchar(60),
    Ride_id varchar(50),
    driver_name varchar(50),
    vehicle_number varchar(50),	
    mode_of_vechicle varchar(50),
    selected_price DECIMAL(10,2),
    time_of_ride TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

select * from ride_receipts;
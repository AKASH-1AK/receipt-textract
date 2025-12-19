import boto3
import pymysql
import uuid
import re

# AWS Textract Client
textract = boto3.client('textract')

# RDS CONFIGURATION
DB_HOST = "your endpoint"
DB_USER = "admin"
DB_PASSWORD = "your password"
DB_NAME = "receipt_db"

def lambda_handler(event, context):

    # 1 GET S3 DETAILS
    bucket_name = event['Records'][0]['s3']['bucket']['name']
    object_key = event['Records'][0]['s3']['object']['key']

    print(f"Processing file: {object_key}")

    # 2️ CALL AMAZON TEXTRACT
    response = textract.analyze_expense(
        Document={
            'S3Object': {
                'Bucket': bucket_name,
                'Name': object_key
            }
        }
    )

    # 3️ EXTRACT DATA
    data = extract_ride_data(response)

    # 4️ INSERT INTO MYSQL
    insert_into_mysql(data)

    return {
        "statusCode": 200,
        "body": "Receipt processed and stored successfully"
    }


# -----------------------------
# DATA EXTRACTION LOGIC
# -----------------------------
def extract_ride_data(response):

    data = {
        "customer_name": "Unknown",
        "ride_id": str(uuid.uuid4())[:10],
        "driver_name": "Unknown",
        "vehicle_number": None,
        "mode_of_vehicle": None,
        "selected_price": 0.00
    }

    for doc in response.get("ExpenseDocuments", []):
        for field in doc.get("SummaryFields", []):

            text = field.get("ValueDetection", {}).get("Text", "").strip()
            field_type = field.get("Type", {}).get("Text", "")

            if "customer" in text.lower():
                data["customer_name"] = text

            elif "driver" in text.lower():
                data["driver_name"] = text

            elif re.search(r'[A-Z]{2}\d{2}[A-Z]{2}\d{4}', text):
                data["vehicle_number"] = text

            elif field_type == "TOTAL":
                try:
                    data["selected_price"] = float(
                        text.replace("₹", "").replace(",", "")
                    )
                except:
                    pass

            elif "bike" in text.lower() or "car" in text.lower():
                data["mode_of_vehicle"] = text

    print("Extracted Data:", data)
    return data


# -----------------------------
# MYSQL INSERT LOGIC
# -----------------------------
def insert_into_mysql(data):

    connection = pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        connect_timeout=10
    )

    cursor = connection.cursor()

    sql = """
        INSERT INTO ride_receipts
        (customer_name, ride_id, driver_name, vehicle_number, mode_of_vehicle, selected_price)
        VALUES (%s, %s, %s, %s, %s, %s)
    """

    cursor.execute(sql, (
        data["customer_name"],
        data["ride_id"],
        data["driver_name"],
        data["vehicle_number"],
        data["mode_of_vehicle"],
        data["selected_price"]
    ))

    connection.commit()
    cursor.close()
    connection.close()
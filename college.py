import oracledb
import redis
import json

# Oracle connection
conn = oracledb.connect(
    user="system",
    password="sashti1234",
    dsn="localhost/XE"
)
cursor = conn.cursor()

# Redis connection
r = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)

# Add member
def add_member():
    member_id = int(input("Enter Member ID: "))
    name = input("Enter Member Name: ")
    department = input("Enter Department: ")
    club_name = input("Enter Club Name: ")
    phone = int(input("Enter Phone Number: "))

    cursor.execute(
        "INSERT INTO club_member VALUES(:1,:2,:3,:4,:5)",
        (member_id, name, department, club_name, phone)
    )
    conn.commit()

    # Store in Redis
    member_data = {
        "id": member_id,
        "name": name,
        "department": department,
        "club": club_name,
        "phone": phone
    }
    r.set(f"member:{member_id}", json.dumps(member_data))

    print("Member Added Successfully")


# View members
def view_members():
    keys = r.keys("member:*")

    print("\nID NAME DEPARTMENT CLUB PHONE")
    print("--------------------------------------------------")

    if keys:
        print("Fetching from Redis Cache")
        for key in keys:
            data = json.loads(r.get(key))
            print(data["id"], data["name"], data["department"], data["club"], data["phone"])
    else:
        print("Fetching from Oracle DB")
        cursor.execute("SELECT * FROM club_member")
        for row in cursor:
            print(row[0], row[1], row[2], row[3], row[4])

            # Cache data in Redis
            member_data = {
                "id": row[0],
                "name": row[1],
                "department": row[2],
                "club": row[3],
                "phone": row[4]
            }
            r.set(f"member:{row[0]}", json.dumps(member_data))


# Update member
def update_member():
    member_id = int(input("Enter Member ID to Update: "))
    department = input("Enter New Department: ")

    cursor.execute(
        "UPDATE club_member SET department=:1 WHERE member_id=:2",
        (department, member_id)
    )
    conn.commit()

    # Update Redis
    if r.exists(f"member:{member_id}"):
        data = json.loads(r.get(f"member:{member_id}"))
        data["department"] = department
        r.set(f"member:{member_id}", json.dumps(data))

    print("Member Updated Successfully")


# Delete member
def delete_member():
    member_id = int(input("Enter Member ID to Delete: "))

    cursor.execute(
        "DELETE FROM club_member WHERE member_id=:1",
        (member_id,)
    )
    conn.commit()

    # Remove from Redis
    r.delete(f"member:{member_id}")

    print("Member Deleted Successfully")


# Menu
while True:
    print("\n------ COLLEGE CLUB MANAGEMENT SYSTEM ------")
    print("1 Add Member")
    print("2 View Members")
    print("3 Update Member")
    print("4 Delete Member")
    print("5 Exit")

    choice = int(input("Enter choice: "))

    if choice == 1:
        add_member()
    elif choice == 2:
        view_members()
    elif choice == 3:
        update_member()
    elif choice == 4:
        delete_member()
    elif choice == 5:
        break
    else:
        print("Invalid Choice")

conn.close()

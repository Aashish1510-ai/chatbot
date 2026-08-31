from langchain_core.tools import tool
#@tool decorator.

# =========================================================
# Employee Leave Data
# =========================================================

employees = {
    "Aashish": {
        "annual_leave": 12,
        "sick_leave": 7,
        "casual_leave": 3
    },

    "Rahul": {
        "annual_leave": 15,
        "sick_leave": 8,
        "casual_leave": 4
    },

    "Priya": {
        "annual_leave": 10,
        "sick_leave": 6,
        "casual_leave": 5
    }
}


# =========================================================
# Helper Function
# =========================================================

def find_employee(employee_name: str):

    # Remove extra spaces from beegi and end.
    employee_name = employee_name.strip()

    # Case-insensitive employee search
    for name in employees:

        if name.lower() == employee_name.lower():
            return name, employees[name]

    return None, None


# =========================================================
# Get Leave Balance
# =========================================================

@tool
def get_leave_balance(employee_name: str) -> str:
    """
    Get the current leave balance of an employee.

    Use this tool when the user asks:
    - How many leaves does employee have?
    - What is employee leave balance?
    - Show employees remaining leaves.
    """

    name, employee = find_employee(employee_name)  #helpher function
#     f"..."       → formatted string
#     f"""..."""   → formatted multi-line string
    if not employee:
        return f"Employee '{employee_name}' not found."

    return f"""
Employee: {name}

Annual Leave: {employee['annual_leave']} days
Sick Leave: {employee['sick_leave']} days
Casual Leave: {employee['casual_leave']} days
"""


# =========================================================
# Check Leave Status
# =========================================================

@tool
def check_leave_status(employee_name: str) -> str:
    """
    Check the current leave request status of an employee.
    """

    name, employee = find_employee(employee_name)

    if not employee:
        return f"Employee '{employee_name}' not found."

    return f"{name} currently has no pending leave requests."


# =========================================================
# Apply Leave
# =========================================================

@tool
def apply_leave(
    employee_name: str,
    leave_type: str,
    days: int
) -> str:
    """
    Apply leave for an employee.

    employee_name:
        Employee name, for example Aashish.

    leave_type:
        Can be:
        - annual_leave
        - sick_leave
        - casual_leave

        Natural language is also accepted:
        - Annual Leave
        - Sick Leave
        - Casual Leave

    days:
        Number of leave days to apply.
    """

    # Find employee
    name, employee = find_employee(employee_name)

    if not employee:
        return f"Employee '{employee_name}' not found."

    # Normalize leave type
    leave_type = (
        leave_type
        .strip()
        .lower()
        .replace(" ", "_")
        .replace("-", "_")
    )

    # Handle common variations
    leave_type_mapping = {

        "annual": "annual_leave",
        "annual_leave": "annual_leave",

        "sick": "sick_leave",
        "sick_leave": "sick_leave",

        "casual": "casual_leave",
        "casual_leave": "casual_leave"
    }

    leave_type = leave_type_mapping.get(leave_type)
    # For:leave_type = "sick"
    # you get:"sick_leave"

    if not leave_type:
        return (
            "Invalid leave type. "
            "Use annual_leave, sick_leave, or casual_leave."
        )

    # Validate number of days
    if days <= 0:
        return "Number of leave days must be greater than zero."

    # Check balance
    available_days = employee[leave_type]

    if available_days < days:
        return (
            f"Insufficient {leave_type.replace('_', ' ')} balance. "
            f"{name} has only {available_days} days remaining."
        )

    # Apply leave
    employee[leave_type] -= days

    return f"""
Leave applied successfully.

Employee: {name}
Leave Type: {leave_type.replace('_', ' ').title()}
Days Applied: {days}
Remaining Balance: {employee[leave_type]} days
"""


# =========================================================
# Add New Employee
# =========================================================

@tool
def add_employee(
    employee_name: str,
    annual_leave: int = 12,
    sick_leave: int = 7,
    casual_leave: int = 3
) -> str:
    """
    Add a new employee with initial leave balances.
    """

    employee_name = employee_name.strip()

    if not employee_name:
        return "Employee name cannot be empty."

    # Check if employee already exists
    _, existing_employee = find_employee(employee_name)   #_ means:I don't care about the first returned value.

    if existing_employee:
        return f"Employee '{employee_name}' already exists."

    if annual_leave < 0 or sick_leave < 0 or casual_leave < 0:
        return "Leave balances cannot be negative."

    employees[employee_name] = {
        "annual_leave": annual_leave,
        "sick_leave": sick_leave,
        "casual_leave": casual_leave
    }

    return f"""
Employee added successfully.

Employee: {employee_name}
Annual Leave: {annual_leave} days
Sick Leave: {sick_leave} days
Casual Leave: {casual_leave} days
"""


# =========================================================
# Reset Employee Leave
# =========================================================

@tool
def reset_leave_balance(
    employee_name: str,
    annual_leave: int = 12,
    sick_leave: int = 7,
    casual_leave: int = 3
) -> str:
    """
    Reset an employee's leave balance to the specified values.
    """

    name, employee = find_employee(employee_name)

    if not employee:
        return f"Employee '{employee_name}' not found."

    if annual_leave < 0 or sick_leave < 0 or casual_leave < 0:
        return "Leave balances cannot be negative."

    employee["annual_leave"] = annual_leave
    employee["sick_leave"] = sick_leave
    employee["casual_leave"] = casual_leave

    return f"""
Leave balance reset successfully.

Employee: {name}

Annual Leave: {annual_leave} days
Sick Leave: {sick_leave} days
Casual Leave: {casual_leave} days
"""


# =========================================================
# List Employees
# =========================================================

@tool
def list_employees() -> str:
    """
    Get a list of all employees.
    """

    if not employees:
        return "No employees found."

    employee_list = "\n".join(  #\n  new line
        f"- {name}"     #-Aashish
        for name in employees
    )

    return f"""
Employees:

{employee_list}
"""
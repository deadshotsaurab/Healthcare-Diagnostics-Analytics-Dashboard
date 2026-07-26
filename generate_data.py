import json
import random
import datetime
import os

# Seed for reproducibility
random.seed(42)

states_cities = {
    "Maharashtra": ["Mumbai", "Pune", "Nagpur", "Nashik"],
    "Delhi NCR": ["New Delhi", "Gurugram", "Noida"],
    "Karnataka": ["Bengaluru", "Mysuru"],
    "Tamil Nadu": ["Chennai", "Coimbatore"],
    "Telangana": ["Hyderabad"]
}

test_catalog = [
    {"name": "Lipid Profile", "category": "Routine", "price": 850, "cost": 320, "tat": 12},
    {"name": "HbA1c Diabetes Test", "category": "Routine", "price": 550, "cost": 180, "tat": 8},
    {"name": "Complete Blood Count (CBC)", "category": "Routine", "price": 350, "cost": 100, "tat": 6},
    {"name": "Thyroid Profile (T3, T4, TSH)", "category": "Specialized", "price": 950, "cost": 380, "tat": 18},
    {"name": "Vitamin D 25-Hydroxy", "category": "Specialized", "price": 1400, "cost": 520, "tat": 24},
    {"name": "Liver Function Test (LFT)", "category": "Routine", "price": 750, "cost": 290, "tat": 10},
    {"name": "Kidney Function Test (KFT)", "category": "Routine", "price": 800, "cost": 310, "tat": 10},
    {"name": "RT-PCR Viral Panel", "category": "Molecular", "price": 1200, "cost": 450, "tat": 14},
    {"name": "Full Body Health Checkup", "category": "Package", "price": 2800, "cost": 950, "tat": 36},
    {"name": "Cardiac Risk Markers", "category": "Specialized", "price": 2200, "cost": 850, "tat": 24}
]

channels = ["App", "Walk-in", "B2B", "Partner"]
genders = ["Male", "Female", "Other"]
age_groups = ["18-25", "26-40", "41-60", "60+"]
complaint_types = ["Sample Collection Delay", "Report Delay", "Staff Behavior", "Billing Error", "Sample Damaged"]
reagents = [
    "Reagent A - Lipid Enzymatic",
    "Reagent B - HbA1c HPLC",
    "Reagent C - CBC Cell Buffer",
    "Reagent D - Thyroid Immunoassay",
    "Reagent E - Vitamin D Reagent",
    "Reagent F - PCR Master Mix"
]

# Generate Dim_Labs
dim_labs = []
lab_counter = 1
for state, cities in states_cities.items():
    for city in cities:
        dim_labs.append({
            "Lab_ID": f"LAB_{lab_counter:03d}",
            "Lab_Name": f"Apex Diagnostics ({city})",
            "City": city,
            "State": state,
            "Tier": "Tier 1" if city in ["Mumbai", "New Delhi", "Bengaluru", "Chennai", "Hyderabad"] else "Tier 2"
        })
        lab_counter += 1

# Generate Dim_Customers (1000 customers)
dim_customers = []
for i in range(1, 1001):
    state = random.choice(list(states_cities.keys()))
    city = random.choice(states_cities[state])
    dim_customers.append({
        "Customer_ID": f"CUST_{i:04d}",
        "Name": f"Customer_{i}",
        "Gender": random.choices(genders, weights=[0.48, 0.48, 0.04])[0],
        "Age_Group": random.choices(age_groups, weights=[0.15, 0.45, 0.30, 0.10])[0],
        "State": state,
        "City": city
    })

# Generate Dim_Phlebotomists (50 phlebotomists)
dim_phlebotomists = []
for i in range(1, 51):
    lab = random.choice(dim_labs)
    dim_phlebotomists.append({
        "Phlebotomist_ID": f"PHLEB_{i:03d}",
        "Name": f"Phleb Staff {i}",
        "Experience_Years": random.randint(1, 15),
        "City": lab["City"],
        "Lab_ID": lab["Lab_ID"]
    })

# Generate Fact_Transactions (5000 transactions over 12 months)
start_date = datetime.date(2025, 1, 1)
fact_transactions = []
fact_feedback = []

for i in range(1, 5001):
    cust = random.choice(dim_customers)
    lab = random.choice([l for l in dim_labs if l["City"] == cust["City"]] or dim_labs)
    phleb = random.choice([p for p in dim_phlebotomists if p["City"] == lab["City"]] or dim_phlebotomists)
    test = random.choice(test_catalog)
    channel = random.choices(channels, weights=[0.45, 0.25, 0.20, 0.10])[0]
    
    booking_date = start_date + datetime.timedelta(days=random.randint(0, 364))
    
    # Financials
    discount_pct = random.choice([0, 0, 0, 0.05, 0.10, 0.15, 0.20]) if channel in ["App", "Partner"] else 0
    discount_amt = round(test["price"] * discount_pct, 2)
    revenue = round(test["price"] - discount_amt, 2)
    cost = test["cost"]
    
    # Operations
    is_rejected = random.random() < (0.04 if phleb["Experience_Years"] < 3 else 0.015)
    actual_tat = round(test["tat"] * random.uniform(0.7, 1.6), 1)
    tat_breach = 1 if actual_tat > test["tat"] else 0
    
    refund_amt = 0.0
    if is_rejected or (tat_breach and random.random() < 0.3):
        refund_amt = round(revenue * random.choice([0.5, 1.0]), 2)
        
    profit = round(revenue - cost - refund_amt, 2)
    rating = random.choices([5, 4, 3, 2, 1], weights=[0.55, 0.25, 0.10, 0.06, 0.04])[0] if not is_rejected else random.choice([1, 2])
    
    tx = {
        "Transaction_ID": f"TX_{i:05d}",
        "Customer_ID": cust["Customer_ID"],
        "Lab_ID": lab["Lab_ID"],
        "Phlebotomist_ID": phleb["Phlebotomist_ID"],
        "Test_Name": test["name"],
        "Category": test["category"],
        "Channel": channel,
        "Booking_Date": booking_date.isoformat(),
        "Revenue": revenue,
        "Cost": cost,
        "Discount": discount_amt,
        "Refund": refund_amt,
        "Profit": profit,
        "TAT_Hours": actual_tat,
        "Target_TAT": test["tat"],
        "TAT_Breach": tat_breach,
        "Is_Rejected": 1 if is_rejected else 0,
        "Rating": rating
    }
    fact_transactions.append(tx)
    
    # Generate Feedback for ratings <= 3 or refunds
    if rating <= 3 or refund_amt > 0:
        fact_feedback.append({
            "Feedback_ID": f"FB_{len(fact_feedback)+1:04d}",
            "Transaction_ID": tx["Transaction_ID"],
            "Lab_ID": lab["Lab_ID"],
            "Customer_ID": cust["Customer_ID"],
            "Complaint_Type": random.choice(complaint_types),
            "Rating": rating,
            "Refund_Amount": refund_amt,
            "Sentiment": "Negative" if rating <= 2 else "Neutral"
        })

# Generate Fact_Inventory (100 inventory entries across labs)
fact_inventory = []
inv_id = 1
for lab in dim_labs:
    for reagent in reagents:
        daily_cons = random.randint(15, 80)
        stock = random.randint(50, 1500)
        days_rem = round(stock / daily_cons, 1)
        if days_rem <= 5:
            days_band = "0-5 Days (Critical)"
        elif days_rem <= 15:
            days_band = "6-15 Days (Low)"
        elif days_rem <= 30:
            days_band = "16-30 Days (Adequate)"
        else:
            days_band = "30+ Days (Optimal)"
            
        fact_inventory.append({
            "Inventory_ID": f"INV_{inv_id:04d}",
            "Lab_ID": lab["Lab_ID"],
            "Reagent_Name": reagent,
            "Stock_Level": stock,
            "Daily_Consumption": daily_cons,
            "Days_Remaining": days_rem,
            "Days_Band": days_band
        })
        inv_id += 1

dataset = {
    "Dim_Labs": dim_labs,
    "Dim_Customers": dim_customers,
    "Dim_Phlebotomists": dim_phlebotomists,
    "Fact_Transactions": fact_transactions,
    "Fact_Feedback": fact_feedback,
    "Fact_Inventory": fact_inventory
}

os.makedirs(r"c:\Users\saura\OneDrive\Desktop\New folder (2)\data", exist_ok=True)
with open(r"c:\Users\saura\OneDrive\Desktop\New folder (2)\data\data.json", "w", encoding="utf-8") as f:
    json.dump(dataset, f, indent=2)

print("Dataset generated successfully!")
print(f"Dim_Labs: {len(dim_labs)}")
print(f"Dim_Customers: {len(dim_customers)}")
print(f"Dim_Phlebotomists: {len(dim_phlebotomists)}")
print(f"Fact_Transactions: {len(fact_transactions)}")
print(f"Fact_Feedback: {len(fact_feedback)}")
print(f"Fact_Inventory: {len(fact_inventory)}")

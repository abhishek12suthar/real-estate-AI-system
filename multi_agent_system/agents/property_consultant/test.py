

# import requests

# # -----------------------------
# # API ENDPOINT
# # -----------------------------
# url = "https://bot-property-search-324285354612.europe-west1.run.app/bot-property-search"

# # -----------------------------
# # HEADERS
# # -----------------------------
# headers = {
#     "Content-Type": "application/json",
#     "apiKey": "AIzaSyD-1z1J9Q7Q6Q1v1Q1v1Q1v1Q1v1Q1v1Q1",
#     "domain": "laik.com.br",
#     "company-domain": "laik.com.br",
#     "db-version": "prod",
#     "userId": "test-user"
# }

# # -----------------------------
# # FILTERS
# # -----------------------------
# developer_id = "6914b17bbd6424220f8909e9"

# locations = [
#     "São Paulo",
#     "Santo André"
# ]

# bedrooms = [1, 2, 3]  # ascending order

# min_budget = 100000
# max_budget = 500000

# limit = 6

# # -----------------------------
# # STORAGE
# # -----------------------------
# results = {}

# # -----------------------------
# # SEARCH LOOP
# # -----------------------------
# for location in locations:

#     print(f"\nSearching location: {location}")

#     for bedroom in bedrooms:

#         payload = {
#             "limit": limit,
#             "developer_id": developer_id,
#             "bedrooms": bedroom,
#             "maxBudget": max_budget,
#             "location": location
#         }

#         print(f"  → Bedroom: {bedroom}")

#         response = requests.post(url, headers=headers, json=payload)

#         if response.status_code != 200:
#             print("API Error:", response.text)
#             continue

#         data = response.json()

#         for prop in data.get("data", []):
#             results[prop["_id"]] = prop


# # -----------------------------
# # PRINT RESULTS
# # -----------------------------
# print("\nTotal Unique Properties:", len(results))
# print("\n------------- PROPERTY LIST -------------\n")

# for prop in results.values():

#     name = prop.get("name")

#     address = prop.get("address", {})
#     city = address.get("city")
#     area = address.get("area")

#     min_price = prop.get("min_price")
#     max_price = prop.get("max_price")

#     min_bed = prop.get("min_bedrooms")
#     max_bed = prop.get("max_bedrooms")

#     status = prop.get("status")

#     print(f"Property: {name}")
#     print(f"Location: {area}, {city}")
#     print(f"Bedrooms: {min_bed}-{max_bed}")
#     print(f"Price: {min_price}-{max_price}")
#     print(f"Status: {status}")
#     print("-"*40)

import requests

url = "https://bot-property-search-324285354612.europe-west1.run.app/bot-property-search"

headers = {
    "Content-Type": "application/json",
    "apiKey": "AIzaSyD-...",
    "domain": "laik.com.br",
    "company-domain": "laik.com.br",
    "db-version": "prod",
    "userId": "test-user"
}

developers = {}

payload = {"limit": 50}

response = requests.post(url, headers=headers, json=payload)

data = response.json()

for prop in data.get("data", []):

    # Try different possible structures
    dev_id = None
    dev_name = None

    # Case 1: direct fields
    if "developer_id" in prop:
        dev_id = prop.get("developer_id")
        dev_name = prop.get("developer_name")

    # Case 2: nested developer
    elif "developer" in prop:
        dev = prop.get("developer", {})
        dev_id = dev.get("_id")
        dev_name = dev.get("name")

    # Case 3: builder field
    elif "builder" in prop:
        dev = prop.get("builder", {})
        dev_id = dev.get("id")
        dev_name = dev.get("name")

    # Store if found
    if dev_id:
        developers[dev_id] = dev_name or "Unknown"

# -----------------------------
# OUTPUT
# -----------------------------
print("\nTOTAL DEVELOPERS FOUND:", len(developers))

for k, v in developers.items():
    print(f"{v} → {k}")
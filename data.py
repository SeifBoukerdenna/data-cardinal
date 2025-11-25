import pandas as pd

# 1. Load ONLY the 'Naics Description' column (fastest method)
# We use 'usecols' to skip loading the rest of the heavy file
print("Loading column... (this takes a few seconds)")
df = pd.read_excel(
    '/Users/malikmacbook/Downloads/quebecEXCEL.xlsx',
    usecols=['Naics Description']  # Ensure this matches your header exactly
)

# 2. Clean the text to ensure 'Restaurant' and 'RESTAURANT' count as one
# We convert to string, lowercase it, and strip whitespace
print("Cleaning text...")
df['clean_desc'] = df['Naics Description'].astype(str).str.lower().str.strip()

# 3. Get the numbers
unique_count = df['clean_desc'].nunique()
top_categories = df['clean_desc'].value_counts().head(20)

# 4. Print Results
print("------------------------------------------------")
print(f"Total UNIQUE Categories found: {unique_count}")
print("------------------------------------------------")
print("\nTop 20 Largest Categories:")
print(top_categories)
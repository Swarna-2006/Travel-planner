from flask import Flask, render_template, request, jsonify
import pandas as pd
import random

app = Flask(__name__)

# Function to load data
def load_data(file_path):
    try:
        destination_df = pd.read_excel(file_path, sheet_name='destination_data')
        purpose_df = pd.read_excel(file_path, sheet_name='purpose_data')
        return destination_df, purpose_df, None   # always 3 values
    except Exception as e:
        return None, None, f"Error loading data from Excel file: {e}"


# Function to recommend a destination
def recommend_destination(destination_df, purpose_df, budget, days, purpose):
    if budget <= 0 or days <= 0:
        return {"error": "Budget and days must be positive numbers!"}
    
    # Calculate matching score
    destination_df['Score'] = (
        1 - abs(destination_df['Budget (USD)'] - budget) / max(budget, 1)
    ) + (
        1 - abs(destination_df['Days'] - days) / max(days, 1)
    ) + (
        destination_df['Destination'].apply(
            lambda dest: 1 if dest in purpose_df[
                purpose_df['Purpose'].str.lower() == purpose.lower()
            ]['Recommended Destination'].values else 0
        )
    )

    if destination_df['Score'].max() <= 0:
        return {"error": "No suitable destinations found based on your inputs."}

    best_match = destination_df.sort_values(by='Score', ascending=False).iloc[0]
    activities = generate_daywise_plan(best_match['Destination'], purpose, days)

    return {
        "Destination": best_match["Destination"],
        "Budget (USD)": int(best_match["Budget (USD)"]),
        "Category": best_match["Category"],
        "Activities": activities
    }


# Function to generate day-wise plans
def generate_daywise_plan(destination, purpose, days):
    activity_templates = {
        "Adventure": [
            f"Explore thrilling hiking trails near {destination}.",
            f"Experience the adrenaline rush with water sports at {destination}.",
            f"Discover the stunning wildlife reserves in {destination}."
        ],
        "Relaxation": [
            f"Unwind by the beach and enjoy the serene environment in {destination}.",
            f"Pamper yourself with a luxurious spa day in {destination}.",
            f"Enjoy the peaceful sunset from a scenic spot in {destination}."
        ],
        "Culture": [
            f"Visit iconic historical landmarks in {destination}.",
            f"Learn about the rich heritage at museums in {destination}.",
            f"Experience the vibrant local markets and cuisine in {destination}."
        ],
        "Honeymoon": [
            f"Stroll along beautiful coastlines in {destination}.",
            f"Delight in a romantic dinner under the stars at {destination}.",
            f"Relax together in a luxury resort at {destination}."
        ]
    }

    default_activities = [
        f"Explore the charming streets of {destination}.",
        f"Enjoy a city tour and savor local delicacies in {destination}."
    ]

    activity_list = activity_templates.get(purpose, default_activities)
    return [f"Day {day}: {random.choice(activity_list)}" for day in range(1, days + 1)]


# Routes
@app.route('/')
def index():
    return render_template('index.html')


@app.route('/recommend', methods=['POST'])
def recommend():
    data = request.json

    budget = data.get('budget')
    days = data.get('days')
    purpose = data.get('purpose')

    file_path = "travel_data.xlsx"

    # FIXED unpacking
    destination_data, purpose_data, error = load_data(file_path)

    if error:
        return jsonify({"error": error}), 500

    recommendation = recommend_destination(destination_data, purpose_data, budget, days, purpose)

    return jsonify(recommendation)


if __name__ == "__main__":
    app.run(debug=True)
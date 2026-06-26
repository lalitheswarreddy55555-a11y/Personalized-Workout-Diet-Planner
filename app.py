import streamlit as st
import os
from dotenv import load_dotenv
import google.generativeai as genai
import json
from datetime import datetime
import time
import math

# Load environment variables (local) OR Streamlit Secrets (cloud)
if 'GOOGLE_API_KEY' in st.secrets:
    GOOGLE_API_KEY = st.secrets["GOOGLE_API_KEY"]  # For Streamlit Cloud
else:
    load_dotenv()
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")   # For local

# Configure Gemini - Using stable model
genai.configure(api_key=GOOGLE_API_KEY)
model = genai.GenerativeModel('models/gemini-3.1-flash-lite')

# Page configuration
st.set_page_config(
    page_title="💪 AI Fitness & Diet Planner",
    page_icon="💪",
    layout="wide"
)

# Custom CSS for better styling
st.markdown("""
<style>
    /* Main title */
    .main-title {
        font-size: 3rem;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .sub-title {
        text-align: center;
        color: #666;
        font-size: 1.1rem;
        margin-bottom: 2rem;
    }
    
    /* Card styling */
    .card {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.07);
        margin-bottom: 1rem;
        border-left: 4px solid #667eea;
    }
    .card-warning {
        border-left-color: #ff6b6b;
        background: #fff5f5;
    }
    .card-success {
        border-left-color: #51cf66;
        background: #f0fff4;
    }
    
    /* Warning banner */
    .warning-banner {
        background: #fff3cd;
        border: 1px solid #ffc107;
        border-radius: 10px;
        padding: 1rem;
        margin: 1rem 0;
        color: #856404;
    }
    
    /* Button styling */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 0.6rem 2rem;
        border-radius: 25px;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
    }
    
    /* Table styling */
    .workout-table {
        width: 100%;
        border-collapse: collapse;
        margin: 1rem 0;
    }
    .workout-table th {
        background: #667eea;
        color: white;
        padding: 10px;
        text-align: left;
    }
    .workout-table td {
        padding: 10px;
        border-bottom: 1px solid #eee;
    }
    .workout-table tr:hover {
        background: #f8f9fa;
    }
    
    /* Plan output styling */
    .plan-output {
        background: white;
        padding: 2rem;
        border-radius: 12px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.07);
        line-height: 1.8;
        font-size: 1rem;
    }
    .plan-output h1, .plan-output h2, .plan-output h3 {
        color: #667eea;
        margin-top: 1.5rem;
    }
    .plan-output ul, .plan-output ol {
        padding-left: 1.5rem;
    }
    
    /* Footer */
    .footer {
        text-align: center;
        padding: 2rem;
        color: #888;
        font-size: 0.9rem;
        border-top: 1px solid #eee;
        margin-top: 2rem;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'profile' not in st.session_state:
    st.session_state.profile = {
        'name': '',
        'gender': 'Male',
        'age': 22,
        'weight': 70,
        'height': 175,
        'goal': 'Lose weight',
        'target_weight': 65,
        'target_timeframe': '2 months',
        'dietary_pref': 'Vegetarian',
        'cuisine': 'Indian',
        'budget': 'Medium',
        'allergies': 'None',
        'workout_days': 5,
        'workout_type': 'Mixed',
        'fitness_level': 'Intermediate',
        'gym_exercise': 'Bench Press',
        'gym_weight': 50,
        'home_exercise': 'Push-ups',
        'home_max': 20,
        'injuries': 'None',
        'heart_condition': False,
        'consulted_doctor': False
    }

# Title
st.markdown('<p class="main-title">💪 AI Fitness & Diet Planner</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-title">Personalized workout and diet plans tailored to your fitness level, culture, and budget</p>', unsafe_allow_html=True)

# Sidebar - User Profile
st.sidebar.title("👤 Your Profile")
st.sidebar.markdown("---")

# Personal Info
st.sidebar.subheader("📋 Personal Info")
name = st.sidebar.text_input("Name", value=st.session_state.profile['name'])
gender = st.sidebar.selectbox(
    "Gender",
    ["Male", "Female", "Non-Binary", "Prefer not to say"],
    index=["Male", "Female", "Non-Binary", "Prefer not to say"].index(
        st.session_state.profile.get('gender', 'Male')
    )
)
age = st.sidebar.number_input("Age", 10, 100, st.session_state.profile['age'])
weight = st.sidebar.number_input("Weight (kg)", 30, 250, st.session_state.profile['weight'])
height = st.sidebar.number_input("Height (cm)", 100, 250, st.session_state.profile['height'])

st.sidebar.markdown("---")
st.sidebar.subheader("🎯 Goals & Preferences")

goal = st.sidebar.selectbox(
    "Fitness Goal",
    ["Lose weight", "Gain muscle", "Maintain weight", "Improve endurance", "Build strength"],
    index=["Lose weight", "Gain muscle", "Maintain weight", "Improve endurance", "Build strength"].index(
        st.session_state.profile['goal']
    ) if st.session_state.profile['goal'] in ["Lose weight", "Gain muscle", "Maintain weight", "Improve endurance", "Build strength"] else 2
)

# Target weight input (only show for weight loss/gain)
if goal in ["Lose weight", "Gain muscle"]:
    target_weight = st.sidebar.number_input(
        f"Target weight (kg) - Goal: {goal}",
        min_value=30,
        max_value=250,
        value=st.session_state.profile.get('target_weight', 65 if goal == "Lose weight" else 75)
    )
else:
    target_weight = weight

if goal in ["Lose weight", "Gain muscle"]:
    target_timeframe = st.sidebar.selectbox(
        "Timeframe to reach goal",
        ["1 month", "2 months", "3 months", "4 months", "6 months"],
        index=["1 month", "2 months", "3 months", "4 months", "6 months"].index(
            st.session_state.profile.get('target_timeframe', '2 months')
        ) if st.session_state.profile.get('target_timeframe') in ["1 month", "2 months", "3 months", "4 months", "6 months"] else 1
    )
else:
    target_timeframe = "N/A"

dietary_pref = st.sidebar.selectbox(
    "🥗 Dietary Preference",
    ["Vegetarian", "Vegan", "Non-Vegetarian", "Eggetarian", "Keto", "Custom"]
)

cuisine = st.sidebar.selectbox(
    "🌍 Preferred Cuisine",
    ["Indian", "Chinese", "Continental", "Mediterranean", "Mexican", "Mixed"]
)

budget = st.sidebar.select_slider(
    "💰 Budget for meals (per day)",
    options=["Very Low", "Low", "Medium", "High", "Premium"]
)

st.sidebar.markdown("---")
st.sidebar.subheader("🏋️ Fitness Level & Experience")

fitness_level = st.sidebar.selectbox(
    "Current Fitness Level",
    ["Beginner", "Intermediate", "Advanced", "Athlete"],
    index=["Beginner", "Intermediate", "Advanced", "Athlete"].index(
        st.session_state.profile.get('fitness_level', 'Intermediate')
    )
)

workout_type = st.sidebar.selectbox(
    "Where do you workout?",
    ["Home workout", "Gym", "Mixed", "Outdoor", "Park/Open space"]
)

workout_days = st.sidebar.slider("📅 Workout days per week", 2, 7, st.session_state.profile['workout_days'])

st.sidebar.markdown("---")
st.sidebar.subheader("💪 Strength Stats")

if workout_type in ["Gym", "Mixed"]:
    gym_exercise = st.sidebar.selectbox(
        "Your main lift (Gym)",
        ["Bench Press", "Squat", "Deadlift", "Overhead Press", "Lat Pulldown"]
    )
    gym_weight = st.sidebar.number_input("How much can you lift (kg)?", 0, 300, 50)
else:
    gym_exercise = "N/A"
    gym_weight = 0

if workout_type in ["Home workout", "Mixed"]:
    home_exercise = st.sidebar.selectbox(
        "Your main bodyweight exercise",
        ["Push-ups", "Pull-ups", "Squats", "Planks", "Lunges"]
    )
    home_max = st.sidebar.number_input("How many can you do max?", 0, 200, 20)
else:
    home_exercise = "N/A"
    home_max = 0

st.sidebar.markdown("---")
st.sidebar.subheader("⚠️ Health & Safety")

injuries = st.sidebar.text_input(
    "Past injuries (if any, describe briefly)",
    value=st.session_state.profile.get('injuries', 'None')
)

heart_condition = st.sidebar.checkbox(
    "Have any heart condition or high blood pressure?",
    value=st.session_state.profile.get('heart_condition', False)
)

consulted_doctor = st.sidebar.checkbox(
    "✅ I've consulted a doctor before starting this program",
    value=st.session_state.profile.get('consulted_doctor', False)
)

allergies = st.sidebar.text_input(
    "Food allergies (comma separated)",
    value=st.session_state.profile.get('allergies', 'None')
)

st.sidebar.markdown("---")

# Emergency Warning Banner
if injuries != "None" and injuries != "":
    st.sidebar.markdown("""
    <div style="background:#ff6b6b20; border-left:4px solid #ff6b6b; padding:0.8rem; border-radius:8px;">
        <b style="color:#ff6b6b;">⚠️ Injury Alert:</b>
        <p style="color:#666; font-size:0.9rem; margin:0;">You've reported past injuries. 
        <b>Please consult a doctor</b> before starting any heavy lifting.</p>
    </div>
    """, unsafe_allow_html=True)

if heart_condition:
    st.sidebar.markdown("""
    <div style="background:#ff6b6b20; border-left:4px solid #dc3545; padding:0.8rem; border-radius:8px;">
        <b style="color:#dc3545;">❤️ Medical Advisory:</b>
        <p style="color:#666; font-size:0.9rem; margin:0;">You've indicated heart conditions. 
        <b>Please get medical clearance</b> before starting any workout program.</p>
    </div>
    """, unsafe_allow_html=True)

if st.sidebar.button("💾 Update Profile", use_container_width=True):
    st.session_state.profile.update({
        'name': name,
        'gender': gender,
        'age': age,
        'weight': weight,
        'height': height,
        'goal': goal,
        'target_weight': target_weight,
        'target_timeframe': target_timeframe,
        'dietary_pref': dietary_pref,
        'cuisine': cuisine,
        'budget': budget,
        'allergies': allergies,
        'workout_days': workout_days,
        'workout_type': workout_type,
        'fitness_level': fitness_level,
        'gym_exercise': gym_exercise,
        'gym_weight': gym_weight,
        'home_exercise': home_exercise,
        'home_max': home_max,
        'injuries': injuries,
        'heart_condition': heart_condition,
        'consulted_doctor': consulted_doctor
    })
    st.sidebar.success("✅ Profile updated!")

# Main content - Health Metrics Summary
col1, col2, col3, col4, col5 = st.columns(5)
with col1:
    st.metric("Weight", f"{weight} kg", delta=None)
with col2:
    bmi = round(weight / ((height/100) ** 2), 1)
    st.metric("BMI", bmi, delta=None)
with col3:
    st.metric("Goal", goal.split()[0], delta=None)
with col4:
    st.metric("Fitness Level", fitness_level, delta=None)
with col5:
    st.metric("Gender", gender, delta=None)

# Show target weight difference
if goal in ["Lose weight", "Gain muscle"]:
    diff = target_weight - weight
    if diff < 0:
        st.info(f"🎯 Target: {target_weight} kg (You need to lose {abs(diff)} kg)")
    elif diff > 0:
        st.info(f"🎯 Target: {target_weight} kg (You need to gain {diff} kg)")
    else:
        st.info(f"🎯 Target: {target_weight} kg (You're already at your target!)")

# Safety Warning
has_risks = (injuries != "None" and injuries != "") or heart_condition
if has_risks:
    st.markdown("""
    <div style="background:#fff3cd; border:2px solid #ffc107; border-radius:12px; padding:1rem; margin:1rem 0;">
        <b style="color:#856404;">⚠️ MEDICAL ADVISORY:</b>
        <p style="color:#856404; margin:0.3rem 0;">
            You have reported past injuries or medical conditions. 
            <b>PLEASE CONSULT A DOCTOR</b> before starting any workout program.
            The AI will adjust recommendations to be safe and low-impact.
        </p>
    </div>
    """, unsafe_allow_html=True)

# Create tabs
tab1, tab2, tab3 = st.tabs(["📋 Generate Plan", "📊 Your Plan", "❓ Ask AI"])

with tab1:
    st.subheader("🎯 Generate Your Personalized Plan")
    
    col1, col2 = st.columns(2)
    
    with col1:
        with st.container():
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown("**📋 Your Profile Summary**")
            st.write(f"👤 **Name:** {st.session_state.profile['name'] or 'Not set'}")
            st.write(f"⚥ **Gender:** {st.session_state.profile.get('gender', 'Not set')}")
            st.write(f"🎯 **Goal:** {st.session_state.profile['goal']}")
            if goal in ["Lose weight", "Gain muscle"]:
                st.write(f"🎯 **Target Weight:** {st.session_state.profile.get('target_weight', 'Not set')} kg")
                st.write(f"⏰ **Timeframe:** {st.session_state.profile.get('target_timeframe', 'Not set')}")
            st.write(f"🍽️ **Diet:** {st.session_state.profile['dietary_pref']}")
            st.write(f"🌍 **Cuisine:** {st.session_state.profile['cuisine']}")
            st.write(f"💰 **Budget:** {st.session_state.profile['budget']}")
            st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        with st.container():
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown("**💪 Fitness Summary**")
            st.write(f"🏋️ **Level:** {st.session_state.profile.get('fitness_level', 'Not set')}")
            st.write(f"📅 **Days/Week:** {st.session_state.profile['workout_days']}")
            st.write(f"📍 **Workout:** {st.session_state.profile['workout_type']}")
            if st.session_state.profile.get('gym_weight', 0) > 0:
                st.write(f"🏋️ **Main Lift:** {st.session_state.profile.get('gym_exercise', 'N/A')} - {st.session_state.profile.get('gym_weight', 0)} kg")
            if st.session_state.profile.get('home_max', 0) > 0:
                st.write(f"💪 **Bodyweight:** {st.session_state.profile.get('home_exercise', 'N/A')} - {st.session_state.profile.get('home_max', 0)} reps")
            st.markdown('</div>', unsafe_allow_html=True)
    
    # Additional inputs
    st.markdown("---")
    col3, col4 = st.columns(2)
    
    with col3:
        specific_goal = st.text_area(
            "🎯 Specific goals or requirements",
            placeholder="E.g., I want to build muscle in arms, improve cardiovascular health, lose belly fat"
        )
    
    with col4:
        food_restrictions = st.text_area(
            "🚫 Food restrictions (if any)",
            placeholder="E.g., No dairy, no gluten, no sugar"
        )
    
    # Safety check before generation
    if has_risks and not consulted_doctor:
        st.markdown("""
        <div style="background:#ff6b6b20; border:2px solid #ff6b6b; border-radius:12px; padding:1rem;">
            <b style="color:#ff6b6b;">⚠️ Medical Advisory:</b>
            <p style="color:#666;">You have reported health conditions. Please consult a doctor first.
            <br>Check the box in sidebar: ✅ "I've consulted a doctor" to continue.</p>
        </div>
        """, unsafe_allow_html=True)
    
    if st.button("🚀 Generate My Plan", type="primary", use_container_width=True):
        if has_risks and not consulted_doctor:
            st.error("❌ Please consult a doctor and check the box in the sidebar before generating a plan.")
        else:
            with st.spinner("🧠 AI is creating your personalized plan..."):
                # Build the enhanced prompt with all new features
                prompt = f"""
You are an expert fitness and nutrition coach with medical knowledge. Create a personalized 7-day workout and diet plan for the following person:

**USER PROFILE:**
- Name: {st.session_state.profile['name'] or 'User'}
- Gender: {st.session_state.profile.get('gender', 'Not specified')}
- Age: {st.session_state.profile['age']}
- Weight: {st.session_state.profile['weight']} kg
- Height: {st.session_state.profile['height']} cm
- Goal: {st.session_state.profile['goal']}
- Target Weight: {st.session_state.profile.get('target_weight', 'N/A')} kg
- Timeframe: {st.session_state.profile.get('target_timeframe', 'N/A')}
- Dietary Preference: {st.session_state.profile['dietary_pref']}
- Preferred Cuisine: {st.session_state.profile['cuisine']}
- Budget Level: {st.session_state.profile['budget']}
- Food Allergies: {st.session_state.profile.get('allergies', 'None')}

**FITNESS PROFILE:**
- Fitness Level: {st.session_state.profile.get('fitness_level', 'Intermediate')}
- Workout Type: {st.session_state.profile['workout_type']}
- Workout Days per Week: {st.session_state.profile['workout_days']}
- Main Gym Exercise: {st.session_state.profile.get('gym_exercise', 'N/A')}
- Max Weight (kg): {st.session_state.profile.get('gym_weight', 0)}
- Main Bodyweight Exercise: {st.session_state.profile.get('home_exercise', 'N/A')}
- Max Reps: {st.session_state.profile.get('home_max', 0)}

**HEALTH & SAFETY:**
- Past Injuries: {st.session_state.profile.get('injuries', 'None')}
- Heart Condition: {st.session_state.profile.get('heart_condition', False)}
- Consulted Doctor: {st.session_state.profile.get('consulted_doctor', False)}
- Specific Goals: {specific_goal or 'None provided'}
- Food Restrictions: {food_restrictions or 'None provided'}

**SAFETY INSTRUCTIONS (CRITICAL):**
- If user has any injuries, provide LOW-IMPACT alternatives
- If user has heart conditions, include a MEDICAL WARNING and suggest light exercises only
- Always include a DISCLAIMER to consult a doctor
- Suggest gradual progression to avoid injury

**OUTPUT FORMAT - Provide a well-structured plan with these sections:**

**1. ⚠️ DISCLAIMER** - Medical advisory

**2. 📋 OVERVIEW & STRATEGY** - Approach based on user's profile including:
   - Calculate BMR (Basal Metabolic Rate) based on gender, age, weight, height
   - Calculate TDEE (Total Daily Energy Expenditure)
   - Show calorie deficit/surplus needed to reach target weight
   - Estimate time to reach target weight based on goal

**3. 🏋️ 7-DAY WORKOUT PLAN** - Use a TABLE format with these columns:
   | Day | Exercise | Sets | Reps | Weight | Rest Between Sets | Rest Between Exercises | Notes |
   
   IMPORTANT: Format exercises like this example:
   - "Decline Push-ups: 4 sets × 10-12 reps, 1 min rest between sets, 2 min rest before next exercise"
   - Include warm-up (5 min light cardio + dynamic stretches)
   - Include cool-down (5 min static stretches)
   - Each day should be different muscle groups
   - Make it progressive (beginner to advanced variations)

**4. 🍽️ 7-DAY DIET PLAN** - Use a TABLE format with these columns:
   | Day | Meal | Food Items | Calories | Protein (g) | Carbs (g) | Fats (g) | Notes |
   
   - Include breakfast, lunch, dinner, snacks
   - Culturally appropriate food
   - Budget-friendly ingredients
   - Show total daily calories and macros

**5. 📊 NUTRITIONAL SUMMARY** - Table showing:
   | Day | Total Calories | Protein (g) | Carbs (g) | Fats (g) | Calorie Surplus/Deficit |
   
**6. 💪 WORKOUT CALORIES BURNED ESTIMATE** - Table showing:
   | Day | Exercise | Estimated Calories Burned | Total Daily Burn |
   
**7. 🛒 SHOPPING LIST** - Organized by category (Vegetables, Proteins, Grains, etc.)

**8. 📈 PROGRESS TRACKING** - How to track:
   - Weight tracking schedule
   - Strength progression (increase weight/reps each week)
   - Measurements to track

**9. ⏰ TIME TO REACH GOAL** - Based on:
   - Current weight: {st.session_state.profile['weight']} kg
   - Target weight: {st.session_state.profile.get('target_weight', 'N/A')} kg
   - Daily calorie deficit/surplus
   - Estimated weeks to reach target

**10. 💡 TIPS & RECOMMENDATIONS** - Safety, modifications, hydration, sleep

Make it practical, safe, and tailored to their fitness level and goals. Use TABLES for workout and diet sections.
"""
                
                try:
                    response = model.generate_content(prompt)
                    st.session_state.generated_plan = response.text
                    st.session_state.last_generated = datetime.now().strftime("%Y-%m-%d %H:%M")
                    st.success("✅ Plan generated successfully!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error generating plan: {str(e)}")

with tab2:
    st.subheader("📊 Your Personalized Plan")
    
    if 'generated_plan' in st.session_state and st.session_state.generated_plan:
        with st.expander("📋 View Plan", expanded=True):
            st.markdown('<div class="plan-output">', unsafe_allow_html=True)
            st.markdown(st.session_state.generated_plan)
            st.markdown('</div>', unsafe_allow_html=True)
        
        # Download options
        col1, col2, col3 = st.columns(3)
        with col1:
            plan_text = st.session_state.generated_plan
            st.download_button(
                label="📥 Download as Text",
                data=plan_text,
                file_name=f"fitness_plan_{datetime.now().strftime('%Y%m%d_%H%M')}.txt",
                mime="text/plain"
            )
        
        with col2:
            # Simple HTML version
            html_content = f"""
            <html>
            <head><title>Fitness Plan</title>
            <style>
                body{{font-family:Arial;padding:20px;max-width:1000px;margin:auto;line-height:1.8;}}
                table{{width:100%;border-collapse:collapse;margin:1rem 0;}}
                th{{background:#667eea;color:white;padding:10px;text-align:left;}}
                td{{padding:10px;border:1px solid #ddd;}}
                tr:nth-child(even){{background:#f9f9f9;}}
                h1,h2,h3{{color:#667eea;}}
            </style>
            </head>
            <body>
            <h1>💪 Personalized Fitness Plan</h1>
            <p><b>Generated:</b> {st.session_state.get('last_generated', '')}</p>
            <hr>
            {st.session_state.generated_plan.replace('\\n', '<br>')}
            </body>
            </html>
            """
            st.download_button(
                label="📄 Download as HTML",
                data=html_content,
                file_name=f"fitness_plan_{datetime.now().strftime('%Y%m%d_%H%M')}.html",
                mime="text/html"
            )
        
        with col3:
            st.info(f"📅 Generated: {st.session_state.get('last_generated', '')}")
    else:
        st.info("👈 Go to the 'Generate Plan' tab to create your personalized plan first.")

with tab3:
    st.subheader("❓ Ask AI About Your Plan")
    
    if 'generated_plan' in st.session_state:
        user_question = st.text_input("Ask a question about your plan:")
        
        if user_question and st.button("Ask"):
            with st.spinner("Thinking..."):
                prompt = f"""
Based on this fitness plan:
{st.session_state.generated_plan[:3000]}

Answer this question: {user_question}

Provide a helpful, practical, and safe response. Include medical disclaimers if relevant.
"""
                response = model.generate_content(prompt)
                st.write(response.text)
    else:
        st.info("Generate a plan first to ask questions about it.")

# Footer
st.markdown("---")
st.markdown("""
<div class="footer">
    💪 Built with Streamlit & Google Gemini AI | Personalized Fitness & Diet Planner
    <br>
    <span style="font-size:0.8rem; color:#999;">
        ⚠️ Always consult a healthcare professional before starting any fitness program.
    </span>
</div>
""", unsafe_allow_html=True)

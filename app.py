"""
Flow Bridge - AI-Powered Platform
Main application file with dashboard and all 8 AI agents
"""

import streamlit as st
import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Any
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Page configuration
st.set_page_config(
    page_title="Flow Bridge",
    page_icon="🌉",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Data storage directory
DATA_DIR = "data"
os.makedirs(DATA_DIR, exist_ok=True)

# ============================================
# DATA STORAGE UTILITIES
# ============================================

def load_json(filename: str) -> Dict:
    """Load data from JSON file"""
    filepath = os.path.join(DATA_DIR, filename)
    if os.path.exists(filepath):
        with open(filepath, 'r') as f:
            return json.load(f)
    return {}

def save_json(filename: str, data: Dict):
    """Save data to JSON file"""
    filepath = os.path.join(DATA_DIR, filename)
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2)

# ============================================
# AGENT 1: EXAM PLANNER AGENT
# ============================================

def exam_planner_agent():
    st.header("📚 Exam Planner Agent")
    st.markdown("Generate personalized study schedules for your exams")
    
    # Load existing schedules
    schedules = load_json("exam_schedules.json")
    
    with st.form("exam_planner_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            exam_date = st.date_input("Exam Date", min_value=datetime.now().date())
            daily_hours = st.number_input("Daily Available Study Hours", min_value=1, max_value=24, value=4)
            priority = st.selectbox("Priority Level", ["High", "Medium", "Low"])
        
        with col2:
            subjects_input = st.text_area("Subjects (comma-separated)", placeholder="Math, Physics, Chemistry")
            syllabus_sizes = st.text_area("Syllabus Size per Subject (comma-separated)", 
                                         placeholder="Large, Medium, Small")
        
        submitted = st.form_submit_button("Generate Study Schedule")
        
        if submitted:
            subjects = [s.strip() for s in subjects_input.split(",") if s.strip()]
            sizes = [s.strip() for s in syllabus_sizes.split(",") if s.strip()]
            
            if len(subjects) != len(sizes):
                st.error("Number of subjects must match number of syllabus sizes")
            elif subjects:
                # Generate schedule
                schedule_id = f"schedule_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                days_until_exam = (exam_date - datetime.now().date()).days
                
                if days_until_exam <= 0:
                    st.error("Exam date must be in the future")
                else:
                    # Calculate study plan
                    # TODO: Integrate with AI API for intelligent scheduling
                    # For now, distribute subjects evenly across days
                    schedule = generate_study_schedule(subjects, sizes, days_until_exam, daily_hours, priority)
                    
                    schedules[schedule_id] = {
                        "exam_date": exam_date.isoformat(),
                        "subjects": subjects,
                        "syllabus_sizes": sizes,
                        "daily_hours": daily_hours,
                        "priority": priority,
                        "schedule": schedule,
                        "created_at": datetime.now().isoformat()
                    }
                    
                    save_json("exam_schedules.json", schedules)
                    st.success("Study schedule generated successfully!")
                    st.rerun()
    
    # Display existing schedules
    if schedules:
        st.subheader("Your Study Schedules")
        
        for schedule_id, schedule_data in schedules.items():
            with st.expander(f"📅 Exam on {schedule_data['exam_date']} - {len(schedule_data['subjects'])} subjects"):
                display_schedule(schedule_id, schedule_data, schedules)

def generate_study_schedule(subjects: List[str], sizes: List[str], days: int, daily_hours: int, priority: str) -> List[Dict]:
    """Generate day-wise study schedule"""
    # TODO: Replace with AI-powered intelligent scheduling
    # This is placeholder logic - distribute subjects across days
    
    schedule = []
    subject_index = 0
    
    for day in range(1, days + 1):
        day_date = (datetime.now() + timedelta(days=day)).date()
        
        # Assign subjects to days (round-robin)
        day_subjects = []
        for i in range(len(subjects)):
            if (day - 1) % len(subjects) == i or day <= len(subjects):
                day_subjects.append({
                    "subject": subjects[i],
                    "size": sizes[i] if i < len(sizes) else "Medium",
                    "hours": daily_hours // len(subjects) if len(subjects) > 0 else daily_hours
                })
        
        schedule.append({
            "day": day,
            "date": day_date.isoformat(),
            "subjects": day_subjects[:2] if day_subjects else [{"subject": subjects[0] if subjects else "Review", "size": "Medium", "hours": daily_hours}],
            "completed": False
        })
    
    return schedule

def display_schedule(schedule_id: str, schedule_data: Dict, all_schedules: Dict):
    """Display study schedule in table format with checkboxes"""
    schedule = schedule_data.get("schedule", [])
    
    if not schedule:
        st.info("No schedule generated yet")
        return
    
    # Progress tracking
    completed_days = sum(1 for day in schedule if day.get("completed", False))
    total_days = len(schedule)
    progress = (completed_days / total_days * 100) if total_days > 0 else 0
    
    st.metric("Progress", f"{completed_days}/{total_days} days", f"{progress:.1f}%")
    
    # Schedule table
    for day_plan in schedule:
        col1, col2, col3 = st.columns([1, 3, 1])
        
        with col1:
            completed = st.checkbox(
                f"Day {day_plan['day']}",
                value=day_plan.get("completed", False),
                key=f"day_{schedule_id}_{day_plan['day']}"
            )
            if completed != day_plan.get("completed", False):
                day_plan["completed"] = completed
                all_schedules[schedule_id] = schedule_data
                save_json("exam_schedules.json", all_schedules)
                st.rerun()
        
        with col2:
            st.write(f"**Date:** {day_plan['date']}")
            for subject_info in day_plan.get("subjects", []):
                st.write(f"- {subject_info['subject']} ({subject_info['size']}) - {subject_info['hours']} hours")
        
        with col3:
            st.caption(f"Day {day_plan['day']}")

# ============================================
# AGENT 2: RESOURCE COLLECTOR AGENT
# ============================================

def resource_collector_agent():
    st.header("📦 Resource Collector Agent")
    st.markdown("Find and organize study resources for your subjects")
    
    # Load resources
    resources = load_json("resources.json")
    bookmarks = load_json("bookmarks.json")
    
    # Search form
    with st.form("resource_search_form"):
        subject = st.text_input("Subject Name", placeholder="e.g., Mathematics, Physics")
        search = st.form_submit_button("🔍 Search Resources")
        
        if search and subject:
            # TODO: Integrate with AI API for intelligent resource discovery
            # Placeholder: Generate dummy resources
            found_resources = generate_resources(subject)
            
            if subject not in resources:
                resources[subject] = []
            
            resources[subject].extend(found_resources)
            save_json("resources.json", resources)
            st.success(f"Found {len(found_resources)} resources for {subject}")
    
    # Display resources by subject
    if resources:
        st.subheader("Available Resources")
        
        selected_subject = st.selectbox("Select Subject", list(resources.keys()))
        
        if selected_subject and resources[selected_subject]:
            resource_list = resources[selected_subject]
            
            for idx, resource in enumerate(resource_list):
                with st.container():
                    col1, col2, col3 = st.columns([3, 1, 1])
                    
                    with col1:
                        st.write(f"**{resource['name']}**")
                        st.caption(f"Type: {resource['type']} | Source: {resource['source']}")
                        st.write(resource['description'])
                    
                    with col2:
                        st.metric("Credibility", f"{resource['credibility']}/10")
                    
                    with col3:
                        resource_id = f"{selected_subject}_{idx}"
                        is_bookmarked = resource_id in bookmarks
                        
                        if st.button("⭐" if is_bookmarked else "☆", key=f"bookmark_{resource_id}"):
                            if is_bookmarked:
                                del bookmarks[resource_id]
                            else:
                                bookmarks[resource_id] = {
                                    "resource": resource,
                                    "subject": selected_subject,
                                    "bookmarked_at": datetime.now().isoformat()
                                }
                            save_json("bookmarks.json", bookmarks)
                            st.rerun()
                    
                    # Tags
                    if "tags" in resource:
                        st.write("Tags: " + ", ".join([f"`{tag}`" for tag in resource["tags"]]))
                    
                    st.divider()

def generate_resources(subject: str) -> List[Dict]:
    """Generate placeholder resources for a subject"""
    # TODO: Replace with AI-powered resource discovery from web/APIs
    resource_types = ["Notes", "PDF", "Video", "Article"]
    sources = ["Khan Academy", "Coursera", "YouTube", "Academic Paper", "Textbook"]
    
    resources = []
    for i in range(5):  # Generate 5 dummy resources
        resources.append({
            "name": f"{subject} Resource {i+1}",
            "type": resource_types[i % len(resource_types)],
            "source": sources[i % len(sources)],
            "description": f"Comprehensive {subject.lower()} content covering key concepts and examples",
            "credibility": 7 + (i % 3),  # 7-9
            "tags": [subject, resource_types[i % len(resource_types)].lower()],
            "url": f"https://example.com/{subject.lower()}/resource{i+1}"  # Placeholder
        })
    
    return resources

# ============================================
# AGENT 3: DOUBT SOLVER AGENT
# ============================================

def doubt_solver_agent():
    st.header("💡 Doubt Solver Agent")
    st.markdown("Get instant explanations and step-by-step solutions")
    
    # Load chat history
    chat_history = load_json("doubt_chat.json")
    
    # Display chat history
    st.subheader("Chat History")
    chat_container = st.container()
    
    with chat_container:
        if "messages" not in chat_history:
            chat_history["messages"] = []
        
        for msg in chat_history["messages"]:
            if msg["role"] == "user":
                with st.chat_message("user"):
                    st.write(msg["content"])
            else:
                with st.chat_message("assistant"):
                    st.write(msg["content"])
    
    # Chat input
    user_question = st.chat_input("Ask your question here...")
    
    if user_question:
        # Add user message
        chat_history["messages"].append({
            "role": "user",
            "content": user_question,
            "timestamp": datetime.now().isoformat()
        })
        
        # Generate AI response
        # TODO: Integrate with LLM API (OpenAI, Anthropic, etc.)
        response = generate_doubt_response(user_question)
        
        chat_history["messages"].append({
            "role": "assistant",
            "content": response,
            "timestamp": datetime.now().isoformat()
        })
        
        save_json("doubt_chat.json", chat_history)
        st.rerun()

def generate_doubt_response(question: str) -> str:
    """Generate AI response to user's question"""
    # TODO: Replace with actual LLM API call
    # Placeholder response
    return f"""**Explanation:**
This is a placeholder response to your question: "{question}"

**Step-by-step Solution:**
1. Understand the problem: Analyze what is being asked
2. Identify key concepts: Break down the question into components
3. Apply relevant principles: Use appropriate formulas/theorems
4. Solve step by step: Work through the solution methodically
5. Verify the answer: Check if the solution makes sense

**Additional Notes:**
- This is a placeholder response
- Replace this function with actual AI API integration
- Consider context from previous messages for follow-up questions
"""

# ============================================
# AGENT 4: MENTOR AGENT
# ============================================

def mentor_agent():
    st.header("🎯 Mentor Agent")
    st.markdown("Track your progress and get personalized guidance")
    
    # Load tracking data
    tracking_data = load_json("mentor_tracking.json")
    
    # Weekly tracking form
    with st.form("weekly_tracking_form"):
        st.subheader("Weekly Progress Tracking")
        
        col1, col2 = st.columns(2)
        
        with col1:
            study_days = st.number_input("Days Studied This Week", min_value=0, max_value=7, value=0)
            tasks_completed = st.number_input("Tasks Completed", min_value=0, value=0)
        
        with col2:
            study_hours = st.number_input("Total Study Hours", min_value=0.0, value=0.0)
            consistency_score = st.slider("Consistency Score (1-10)", 1, 10, 5)
        
        submitted = st.form_submit_button("Submit Weekly Report")
        
        if submitted:
            week_id = datetime.now().strftime("%Y-W%U")
            tracking_data[week_id] = {
                "study_days": study_days,
                "tasks_completed": tasks_completed,
                "study_hours": study_hours,
                "consistency_score": consistency_score,
                "submitted_at": datetime.now().isoformat()
            }
            save_json("mentor_tracking.json", tracking_data)
            st.success("Weekly report submitted!")
            st.rerun()
    
    # Display feedback
    if tracking_data:
        st.subheader("Your Progress & Feedback")
        
        # Get latest week
        latest_week = max(tracking_data.keys()) if tracking_data else None
        
        if latest_week:
            week_data = tracking_data[latest_week]
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Study Days", week_data["study_days"], "out of 7")
            with col2:
                st.metric("Tasks Completed", week_data["tasks_completed"])
            with col3:
                st.metric("Study Hours", f"{week_data['study_hours']:.1f}")
            with col4:
                st.metric("Consistency", f"{week_data['consistency_score']}/10")
            
            # Generate feedback
            feedback = generate_mentor_feedback(week_data)
            
            st.subheader("📝 Weekly Feedback")
            st.info(feedback["message"])
            
            st.subheader("💪 Improvement Tips")
            for tip in feedback["tips"]:
                st.write(f"• {tip}")
            
            st.subheader("📊 Study Habits Suggestion")
            st.write(feedback["habit_suggestion"])

def generate_mentor_feedback(week_data: Dict) -> Dict:
    """Generate mentor feedback based on tracking data"""
    # TODO: Integrate with AI for personalized feedback
    study_days = week_data["study_days"]
    consistency = week_data["consistency_score"]
    
    if study_days >= 5 and consistency >= 7:
        message = "Excellent work! You're maintaining great consistency. Keep it up! 🎉"
        tips = [
            "Continue your current study schedule",
            "Try to maintain this momentum",
            "Consider adding advanced topics to your routine"
        ]
        habit = "Maintain your current study routine - it's working well!"
    elif study_days >= 3:
        message = "Good progress! You're on the right track. Try to increase consistency."
        tips = [
            "Aim for at least 5 study days per week",
            "Set specific study times each day",
            "Break down large tasks into smaller chunks"
        ]
        habit = "Try studying at the same time each day to build a habit"
    else:
        message = "Let's work on building a consistent study routine. Every day counts! 💪"
        tips = [
            "Start with just 30 minutes of study daily",
            "Remove distractions during study time",
            "Track your progress to stay motivated"
        ]
        habit = "Start with small, achievable daily goals and gradually increase"
    
    return {
        "message": message,
        "tips": tips,
        "habit_suggestion": habit
    }

# ============================================
# AGENT 5: MEETING SCHEDULER AGENT
# ============================================

def meeting_scheduler_agent():
    st.header("📅 Meeting Scheduler Agent")
    st.markdown("Schedule meetings and detect conflicts")
    
    # Load meetings
    meetings = load_json("meetings.json")
    
    # Create meeting form
    with st.form("meeting_form"):
        st.subheader("Create New Meeting")
        
        col1, col2 = st.columns(2)
        
        with col1:
            title = st.text_input("Meeting Title")
            meeting_date = st.date_input("Date", min_value=datetime.now().date())
        
        with col2:
            meeting_time = st.time_input("Time")
            duration = st.number_input("Duration (minutes)", min_value=15, value=60, step=15)
        
        submitted = st.form_submit_button("Schedule Meeting")
        
        if submitted and title:
            meeting_datetime = datetime.combine(meeting_date, meeting_time)
            end_datetime = meeting_datetime + timedelta(minutes=duration)
            
            # Check for conflicts
            conflicts = check_meeting_conflicts(meetings, meeting_datetime, end_datetime)
            
            if conflicts:
                st.warning(f"⚠️ Conflict detected with {len(conflicts)} existing meeting(s)")
                for conflict in conflicts:
                    st.write(f"- {conflict['title']} on {conflict['date']} at {conflict['time']}")
            else:
                meeting_id = f"meeting_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                meetings[meeting_id] = {
                    "title": title,
                    "date": meeting_date.isoformat(),
                    "time": meeting_time.strftime("%H:%M"),
                    "duration": duration,
                    "datetime": meeting_datetime.isoformat(),
                    "end_datetime": end_datetime.isoformat(),
                    "created_at": datetime.now().isoformat()
                }
                save_json("meetings.json", meetings)
                st.success("Meeting scheduled successfully!")
                st.rerun()
    
    # Display upcoming meetings
    if meetings:
        st.subheader("Upcoming Meetings")
        
        # Filter and sort meetings
        upcoming = []
        now = datetime.now()
        
        for meeting_id, meeting in meetings.items():
            meeting_dt = datetime.fromisoformat(meeting["datetime"])
            if meeting_dt >= now:
                upcoming.append((meeting_id, meeting))
        
        upcoming.sort(key=lambda x: x[1]["datetime"])
        
        if upcoming:
            for meeting_id, meeting in upcoming:
                with st.container():
                    col1, col2, col3 = st.columns([3, 2, 1])
                    
                    with col1:
                        st.write(f"**{meeting['title']}**")
                        st.caption(f"{meeting['date']} at {meeting['time']} ({meeting['duration']} minutes)")
                    
                    with col2:
                        days_until = (datetime.fromisoformat(meeting["datetime"]) - now).days
                        st.write(f"In {days_until} day(s)")
                    
                    with col3:
                        if st.button("Reschedule", key=f"reschedule_{meeting_id}"):
                            # Simple reschedule - delete and recreate
                            del meetings[meeting_id]
                            save_json("meetings.json", meetings)
                            st.rerun()
                    
                    st.divider()
        else:
            st.info("No upcoming meetings")

def check_meeting_conflicts(meetings: Dict, start: datetime, end: datetime) -> List[Dict]:
    """Check for time conflicts with existing meetings"""
    conflicts = []
    
    for meeting in meetings.values():
        existing_start = datetime.fromisoformat(meeting["datetime"])
        existing_end = datetime.fromisoformat(meeting["end_datetime"])
        
        # Check for overlap
        if not (end <= existing_start or start >= existing_end):
            conflicts.append({
                "title": meeting["title"],
                "date": meeting["date"],
                "time": meeting["time"]
            })
    
    return conflicts

# ============================================
# AGENT 6: TASK DECOMPOSER AGENT
# ============================================

def task_decomposer_agent():
    st.header("✂️ Task Decomposer Agent")
    st.markdown("Break down large tasks into manageable sub-tasks")
    
    # Load tasks
    tasks = load_json("decomposed_tasks.json")
    
    # Decompose task form
    with st.form("task_decomposer_form"):
        task_name = st.text_input("Task/Assignment Name")
        task_description = st.text_area("Description", placeholder="Describe the task...")
        
        submitted = st.form_submit_button("Decompose Task")
        
        if submitted and task_name:
            # Generate sub-tasks
            # TODO: Integrate with AI for intelligent task decomposition
            sub_tasks = decompose_task(task_name, task_description)
            
            task_id = f"task_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            tasks[task_id] = {
                "name": task_name,
                "description": task_description,
                "sub_tasks": sub_tasks,
                "created_at": datetime.now().isoformat()
            }
            
            save_json("decomposed_tasks.json", tasks)
            st.success(f"Task decomposed into {len(sub_tasks)} sub-tasks!")
            st.rerun()
    
    # Display tasks
    if tasks:
        st.subheader("Your Tasks")
        
        for task_id, task_data in tasks.items():
            with st.expander(f"📋 {task_data['name']}"):
                st.write(task_data.get("description", "No description"))
                
                sub_tasks = task_data.get("sub_tasks", [])
                completed_count = sum(1 for st_item in sub_tasks if st_item.get("completed", False))
                total_count = len(sub_tasks)
                progress = (completed_count / total_count * 100) if total_count > 0 else 0
                
                st.metric("Progress", f"{completed_count}/{total_count} completed", f"{progress:.1f}%")
                
                # Sub-tasks checklist
                for idx, sub_task in enumerate(sub_tasks):
                    completed = st.checkbox(
                        sub_task["name"],
                        value=sub_task.get("completed", False),
                        key=f"subtask_{task_id}_{idx}"
                    )
                    
                    if completed != sub_task.get("completed", False):
                        sub_task["completed"] = completed
                        save_json("decomposed_tasks.json", tasks)
                        st.rerun()
                    
                    if sub_task.get("description"):
                        st.caption(f"  └─ {sub_task['description']}")

def decompose_task(task_name: str, description: str) -> List[Dict]:
    """Decompose a task into sub-tasks"""
    # TODO: Replace with AI-powered task decomposition
    # Placeholder: Generate generic sub-tasks
    
    sub_tasks = [
        {"name": "Research and gather information", "description": "Collect all necessary materials and resources", "completed": False},
        {"name": "Plan the approach", "description": "Outline the steps and methodology", "completed": False},
        {"name": "Execute main work", "description": "Complete the primary task components", "completed": False},
        {"name": "Review and refine", "description": "Check for errors and improve quality", "completed": False},
        {"name": "Finalize and submit", "description": "Complete final checks and submit", "completed": False}
    ]
    
    return sub_tasks

# ============================================
# AGENT 7: EMAIL WRITER AGENT
# ============================================

def email_writer_agent():
    st.header("✉️ Email Writer Agent")
    st.markdown("Generate professional emails with customizable tone")
    
    # Load email drafts
    drafts = load_json("email_drafts.json")
    
    # Email generation form
    with st.form("email_writer_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            purpose = st.text_area("Email Purpose", placeholder="What do you want to communicate?")
            recipient = st.text_input("Recipient", placeholder="Name or email")
        
        with col2:
            tone = st.selectbox("Tone", ["Formal", "Friendly", "Urgent", "Casual", "Professional"])
            context = st.text_area("Additional Context (optional)", placeholder="Any specific details to include?")
        
        submitted = st.form_submit_button("Generate Email Draft")
        
        if submitted and purpose:
            # Generate email
            # TODO: Integrate with LLM API for email generation
            email_draft = generate_email(purpose, recipient, tone, context)
            
            draft_id = f"draft_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            drafts[draft_id] = {
                "purpose": purpose,
                "recipient": recipient,
                "tone": tone,
                "context": context,
                "draft": email_draft,
                "created_at": datetime.now().isoformat()
            }
            
            save_json("email_drafts.json", drafts)
            st.success("Email draft generated!")
            st.rerun()
    
    # Display and edit drafts
    if drafts:
        st.subheader("Email Drafts")
        
        for draft_id, draft_data in drafts.items():
            with st.expander(f"📧 To: {draft_data.get('recipient', 'N/A')} - {draft_data['tone']} tone"):
                st.write("**Purpose:**", draft_data["purpose"])
                
                # Editable email text
                edited_draft = st.text_area(
                    "Email Draft",
                    value=draft_data["draft"],
                    height=200,
                    key=f"edit_{draft_id}"
                )
                
                if edited_draft != draft_data["draft"]:
                    draft_data["draft"] = edited_draft
                    save_json("email_drafts.json", drafts)
                
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("Copy to Clipboard", key=f"copy_{draft_id}"):
                        st.code(edited_draft)
                with col2:
                    if st.button("Delete Draft", key=f"delete_{draft_id}"):
                        del drafts[draft_id]
                        save_json("email_drafts.json", drafts)
                        st.rerun()

def generate_email(purpose: str, recipient: str, tone: str, context: str = "") -> str:
    """Generate email draft based on inputs"""
    # TODO: Replace with LLM API call
    # Placeholder email generation
    
    greeting = "Dear" if tone in ["Formal", "Professional"] else "Hi" if tone == "Friendly" else "Hello"
    recipient_name = recipient if recipient else "there"
    
    if tone == "Formal":
        email = f"""{greeting} {recipient_name},

I hope this email finds you well.

{purpose}

{context if context else "Please let me know if you have any questions or need further clarification."}

Best regards,
[Your Name]"""
    elif tone == "Urgent":
        email = f"""{greeting} {recipient_name},

I need to bring the following to your attention:

{purpose}

{context if context else "Please respond at your earliest convenience."}

Thank you,
[Your Name]"""
    else:  # Friendly/Casual
        email = f"""{greeting} {recipient_name},

{purpose}

{context if context else "Let me know what you think!"}

Thanks,
[Your Name]"""
    
    return email

# ============================================
# AGENT 8: INSIGHT AGENT
# ============================================

def insight_agent():
    st.header("📊 Insight Agent")
    st.markdown("Analyze your study patterns and get actionable insights")
    
    # Load all data for analysis
    exam_schedules = load_json("exam_schedules.json")
    mentor_tracking = load_json("mentor_tracking.json")
    decomposed_tasks = load_json("decomposed_tasks.json")
    meetings = load_json("meetings.json")
    
    # Calculate statistics
    stats = calculate_insights(exam_schedules, mentor_tracking, decomposed_tasks, meetings)
    
    # Display summary
    st.subheader("Summary Statistics")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Active Exam Schedules", stats["exam_schedules"])
    with col2:
        st.metric("Weeks Tracked", stats["weeks_tracked"])
    with col3:
        st.metric("Tasks Created", stats["tasks_created"])
    with col4:
        st.metric("Upcoming Meetings", stats["upcoming_meetings"])
    
    # Charts
    if mentor_tracking:
        st.subheader("Study Time Analysis")
        
        # Prepare data for chart
        weeks = sorted(mentor_tracking.keys())
        study_hours = [mentor_tracking[w]["study_hours"] for w in weeks]
        study_days = [mentor_tracking[w]["study_days"] for w in weeks]
        
        if weeks:
            # Study hours chart
            fig_hours = px.bar(
                x=weeks,
                y=study_hours,
                labels={"x": "Week", "y": "Study Hours"},
                title="Study Hours per Week"
            )
            st.plotly_chart(fig_hours, use_container_width=True)
            
            # Study days chart
            fig_days = px.line(
                x=weeks,
                y=study_days,
                labels={"x": "Week", "y": "Study Days"},
                title="Study Days per Week",
                markers=True
            )
            st.plotly_chart(fig_days, use_container_width=True)
    
    # Task completion analysis
    if decomposed_tasks:
        st.subheader("Task Completion Analysis")
        
        total_tasks = len(decomposed_tasks)
        completed_tasks = 0
        total_subtasks = 0
        completed_subtasks = 0
        
        for task_data in decomposed_tasks.values():
            sub_tasks = task_data.get("sub_tasks", [])
            total_subtasks += len(sub_tasks)
            completed_subtasks += sum(1 for st_item in sub_tasks if st_item.get("completed", False))
            
            if all(st_item.get("completed", False) for st_item in sub_tasks):
                completed_tasks += 1
        
        col1, col2 = st.columns(2)
        with col1:
            completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
            st.metric("Task Completion Rate", f"{completion_rate:.1f}%")
        with col2:
            subtask_rate = (completed_subtasks / total_subtasks * 100) if total_subtasks > 0 else 0
            st.metric("Sub-task Completion Rate", f"{subtask_rate:.1f}%")
    
    # Generate recommendations
    st.subheader("💡 Actionable Recommendations")
    recommendations = generate_recommendations(stats, mentor_tracking, decomposed_tasks)
    
    for rec in recommendations:
        st.info(f"• {rec}")

def calculate_insights(exam_schedules: Dict, mentor_tracking: Dict, decomposed_tasks: Dict, meetings: Dict) -> Dict:
    """Calculate summary statistics"""
    # Count active exam schedules (future dates)
    active_schedules = 0
    now = datetime.now().date()
    
    for schedule_data in exam_schedules.values():
        exam_date = datetime.fromisoformat(schedule_data["exam_date"]).date()
        if exam_date >= now:
            active_schedules += 1
    
    # Count upcoming meetings
    upcoming_meetings = 0
    now_dt = datetime.now()
    
    for meeting in meetings.values():
        meeting_dt = datetime.fromisoformat(meeting["datetime"])
        if meeting_dt >= now_dt:
            upcoming_meetings += 1
    
    return {
        "exam_schedules": active_schedules,
        "weeks_tracked": len(mentor_tracking),
        "tasks_created": len(decomposed_tasks),
        "upcoming_meetings": upcoming_meetings
    }

def generate_recommendations(stats: Dict, mentor_tracking: Dict, decomposed_tasks: Dict) -> List[str]:
    """Generate actionable recommendations"""
    # TODO: Integrate with AI for intelligent recommendations
    recommendations = []
    
    if stats["weeks_tracked"] == 0:
        recommendations.append("Start tracking your weekly progress to get personalized insights")
    
    if stats["exam_schedules"] == 0:
        recommendations.append("Create an exam schedule to better plan your study time")
    
    if mentor_tracking:
        latest_week = max(mentor_tracking.keys())
        week_data = mentor_tracking[latest_week]
        
        if week_data["study_days"] < 5:
            recommendations.append(f"Increase study consistency: aim for at least 5 days per week")
        
        if week_data["study_hours"] < 20:
            recommendations.append("Consider increasing weekly study hours gradually")
    
    if stats["tasks_created"] > 0:
        recommendations.append("Break down complex tasks into smaller, manageable sub-tasks")
    
    if not recommendations:
        recommendations.append("Keep up the great work! Maintain your current study routine")
    
    return recommendations

# ============================================
# MAIN DASHBOARD
# ============================================

def main():
    # Sidebar navigation
    st.sidebar.title("🌉 Flow Bridge")
    st.sidebar.markdown("AI-Powered Platform")
    st.sidebar.divider()
    
    # Agent selection
    agent = st.sidebar.radio(
        "Select an Agent",
        [
            "🏠 Dashboard",
            "📚 Exam Planner",
            "📦 Resource Collector",
            "💡 Doubt Solver",
            "🎯 Mentor",
            "📅 Meeting Scheduler",
            "✂️ Task Decomposer",
            "✉️ Email Writer",
            "📊 Insights"
        ]
    )
    
    # Main content area
    if agent == "🏠 Dashboard":
        st.title("Welcome to Flow Bridge")
        st.markdown("### Your AI-Powered Study and Productivity Platform")
        
        st.markdown("""
        **Flow Bridge** provides 8 powerful AI agents to help you excel in your studies:
        
        1. **📚 Exam Planner** - Generate personalized study schedules
        2. **📦 Resource Collector** - Find and organize study materials
        3. **💡 Doubt Solver** - Get instant explanations and solutions
        4. **🎯 Mentor** - Track progress and receive guidance
        5. **📅 Meeting Scheduler** - Schedule meetings with conflict detection
        6. **✂️ Task Decomposer** - Break down large tasks into manageable steps
        7. **✉️ Email Writer** - Generate professional emails
        8. **📊 Insights** - Analyze your study patterns
        
        Select an agent from the sidebar to get started!
        """)
        
        # Quick stats
        st.subheader("Quick Overview")
        col1, col2, col3, col4 = st.columns(4)
        
        exam_schedules = load_json("exam_schedules.json")
        meetings = load_json("meetings.json")
        tasks = load_json("decomposed_tasks.json")
        mentor_tracking = load_json("mentor_tracking.json")
        
        with col1:
            st.metric("Exam Schedules", len(exam_schedules))
        with col2:
            st.metric("Upcoming Meetings", len([m for m in meetings.values() if datetime.fromisoformat(m["datetime"]) >= datetime.now()]))
        with col3:
            st.metric("Active Tasks", len(tasks))
        with col4:
            st.metric("Weeks Tracked", len(mentor_tracking))
    
    elif agent == "📚 Exam Planner":
        exam_planner_agent()
    elif agent == "📦 Resource Collector":
        resource_collector_agent()
    elif agent == "💡 Doubt Solver":
        doubt_solver_agent()
    elif agent == "🎯 Mentor":
        mentor_agent()
    elif agent == "📅 Meeting Scheduler":
        meeting_scheduler_agent()
    elif agent == "✂️ Task Decomposer":
        task_decomposer_agent()
    elif agent == "✉️ Email Writer":
        email_writer_agent()
    elif agent == "📊 Insights":
        insight_agent()

if __name__ == "__main__":
    main()


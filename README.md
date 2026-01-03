# Flow Bridge - AI-Powered Platform

A comprehensive Python-based platform with 8 AI agents designed to help students excel in their studies and manage productivity.

## Features

### 8 AI Agents

1. **📚 Exam Planner Agent** - Generate personalized study schedules with day-wise plans and progress tracking
2. **📦 Resource Collector Agent** - Find and organize study resources with bookmarking and tagging
3. **💡 Doubt Solver Agent** - Chat interface for instant explanations and step-by-step solutions
4. **🎯 Mentor Agent** - Track study consistency and receive personalized feedback
5. **📅 Meeting Scheduler Agent** - Schedule meetings with automatic conflict detection
6. **✂️ Task Decomposer Agent** - Break down large tasks into manageable sub-tasks with progress tracking
7. **✉️ Email Writer Agent** - Generate professional emails with customizable tone
8. **📊 Insight Agent** - Analyze study patterns with charts and actionable recommendations

## Installation

1. Install Python 3.8 or higher
2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

Run the application:
```bash
streamlit run app.py
```

The application will open in your default web browser at `http://localhost:8501`

## Data Storage

All data is stored in JSON files in the `data/` directory:
- `exam_schedules.json` - Study schedules
- `resources.json` - Study resources
- `bookmarks.json` - Bookmarked resources
- `doubt_chat.json` - Chat history
- `mentor_tracking.json` - Weekly progress tracking
- `meetings.json` - Scheduled meetings
- `decomposed_tasks.json` - Task breakdowns
- `email_drafts.json` - Email drafts

## AI Integration

The platform is designed with placeholder AI logic. To integrate with actual AI APIs:

1. **LLM APIs** (for Doubt Solver, Email Writer):
   - Replace placeholder functions with API calls to OpenAI, Anthropic, or similar services
   - Look for `TODO: Integrate with LLM API` comments in the code

2. **Resource Discovery** (for Resource Collector):
   - Integrate with web scraping APIs or educational resource databases
   - Look for `TODO: Replace with AI-powered resource discovery` comments

3. **Intelligent Scheduling** (for Exam Planner):
   - Use AI to optimize study schedules based on learning patterns
   - Look for `TODO: Integrate with AI API for intelligent scheduling` comments

## Project Structure

```
Flow Bridge/
├── app.py              # Main application file
├── requirements.txt    # Python dependencies
├── README.md          # This file
└── data/              # JSON data storage (created automatically)
```

## Features in Detail

### Exam Planner
- Input exam date, subjects, syllabus sizes, and available hours
- Auto-generates day-wise study schedule
- Track progress with checkboxes
- View schedule in organized table format

### Resource Collector
- Search resources by subject
- Bookmark and tag resources
- View credibility scores
- Organize by subject

### Doubt Solver
- Chat-like interface
- Step-by-step explanations
- Support for follow-up questions
- Chat history persistence

### Mentor Agent
- Weekly progress tracking
- Consistency scoring
- Personalized feedback
- Improvement tips and study habit suggestions

### Meeting Scheduler
- Create meetings with date, time, and duration
- Automatic conflict detection
- View upcoming meetings
- Reschedule functionality

### Task Decomposer
- Break large tasks into sub-tasks
- Checklist with progress tracking
- Percentage completion display
- Task management

### Email Writer
- Generate emails based on purpose and tone
- Support for Formal, Friendly, Urgent, Casual, Professional tones
- Editable drafts
- Save and manage multiple drafts

### Insight Agent
- Summary statistics dashboard
- Study time charts (bar and line graphs)
- Task completion analysis
- Actionable recommendations

## Future Enhancements

- Integration with actual AI APIs (OpenAI, Anthropic, etc.)
- User authentication and multi-user support
- Cloud storage integration
- Mobile app version
- Advanced analytics and machine learning insights
- Integration with calendar applications
- Export functionality (PDF, CSV)

## License

This project is open source and available for educational purposes.


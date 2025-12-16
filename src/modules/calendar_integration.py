"""
Google Calendar Integration for JARVIS.
Manages calendar events, schedules, and reminders.
"""
import os
import pickle
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from ..utils.logger import logger
from ..utils.config_loader import get_config


# Scopes for calendar access
SCOPES = ['https://www.googleapis.com/auth/calendar']


class CalendarIntegration:
    """Manages Google Calendar integration."""

    def __init__(self):
        """Initialize calendar integration."""
        self.config = get_config()
        self.credentials_path = self.config.get(
            "modules.calendar.credentials_path", "data/google_calendar_credentials.json"
        )
        self.token_path = self.config.get(
            "modules.calendar.token_path", "data/google_calendar_token.json"
        )
        self.calendar_id = self.config.get("modules.calendar.calendar_id", "primary")

        self.service = None
        self.creds = None

        logger.info("Calendar Integration module initialized")

    def authenticate(self) -> Dict[str, Any]:
        """
        Authenticate with Google Calendar API.

        Returns:
            Dict with success status
        """
        try:
            # Check if token exists
            if os.path.exists(self.token_path):
                with open(self.token_path, 'rb') as token:
                    self.creds = pickle.load(token)

            # If credentials are invalid or don't exist, re-authenticate
            if not self.creds or not self.creds.valid:
                if self.creds and self.creds.expired and self.creds.refresh_token:
                    logger.info("Refreshing calendar credentials...")
                    self.creds.refresh(Request())
                else:
                    if not os.path.exists(self.credentials_path):
                        return {
                            "success": False,
                            "message": f"Credentials file not found: {self.credentials_path}",
                        }

                    logger.info("Starting calendar authentication flow...")
                    flow = InstalledAppFlow.from_client_secrets_file(
                        self.credentials_path, SCOPES
                    )
                    self.creds = flow.run_local_server(port=0)

                # Save credentials
                with open(self.token_path, 'wb') as token:
                    pickle.dump(self.creds, token)

            # Build service
            self.service = build('calendar', 'v3', credentials=self.creds)

            logger.info("Successfully authenticated with Google Calendar")
            return {"success": True, "message": "Calendar authenticated"}

        except Exception as e:
            logger.error(f"Calendar authentication error: {e}")
            return {"success": False, "message": str(e)}

    def get_upcoming_events(self, max_results: int = 10) -> List[Dict[str, Any]]:
        """
        Get upcoming calendar events.

        Args:
            max_results: Maximum number of events to retrieve

        Returns:
            List of event dictionaries
        """
        if not self.service:
            auth_result = self.authenticate()
            if not auth_result["success"]:
                return []

        try:
            # Get current time
            now = datetime.utcnow().isoformat() + 'Z'

            # Call Calendar API
            events_result = self.service.events().list(
                calendarId=self.calendar_id,
                timeMin=now,
                maxResults=max_results,
                singleEvents=True,
                orderBy='startTime'
            ).execute()

            events = events_result.get('items', [])

            formatted_events = []
            for event in events:
                start = event['start'].get('dateTime', event['start'].get('date'))
                formatted_events.append({
                    "summary": event.get('summary', 'No title'),
                    "start": start,
                    "end": event['end'].get('dateTime', event['end'].get('date')),
                    "location": event.get('location', ''),
                    "description": event.get('description', ''),
                })

            logger.info(f"Retrieved {len(formatted_events)} upcoming events")
            return formatted_events

        except Exception as e:
            logger.error(f"Error getting events: {e}")
            return []

    def get_today_schedule(self) -> List[Dict[str, Any]]:
        """Get today's schedule."""
        if not self.service:
            self.authenticate()

        try:
            # Today's date range
            today_start = datetime.now().replace(hour=0, minute=0, second=0).isoformat() + 'Z'
            today_end = datetime.now().replace(hour=23, minute=59, second=59).isoformat() + 'Z'

            events_result = self.service.events().list(
                calendarId=self.calendar_id,
                timeMin=today_start,
                timeMax=today_end,
                singleEvents=True,
                orderBy='startTime'
            ).execute()

            events = events_result.get('items', [])

            formatted_events = []
            for event in events:
                start_str = event['start'].get('dateTime', event['start'].get('date'))
                start_time = datetime.fromisoformat(start_str.replace('Z', '+00:00'))

                formatted_events.append({
                    "time": start_time.strftime("%I:%M %p"),
                    "summary": event.get('summary', 'No title'),
                    "duration": self._calculate_duration(event),
                })

            return formatted_events

        except Exception as e:
            logger.error(f"Error getting today's schedule: {e}")
            return []

    def add_event(
        self,
        summary: str,
        start_time: datetime,
        end_time: datetime,
        description: str = "",
        location: str = "",
    ) -> Dict[str, Any]:
        """
        Add a new calendar event.

        Args:
            summary: Event title
            start_time: Event start time
            end_time: Event end time
            description: Event description
            location: Event location

        Returns:
            Dict with success status and event ID
        """
        if not self.service:
            self.authenticate()

        try:
            event = {
                'summary': summary,
                'location': location,
                'description': description,
                'start': {
                    'dateTime': start_time.isoformat(),
                    'timeZone': 'UTC',
                },
                'end': {
                    'dateTime': end_time.isoformat(),
                    'timeZone': 'UTC',
                },
            }

            event_result = self.service.events().insert(
                calendarId=self.calendar_id, body=event
            ).execute()

            logger.info(f"Event created: {summary} at {start_time}")

            return {
                "success": True,
                "message": f"Event '{summary}' added",
                "event_id": event_result.get('id'),
            }

        except Exception as e:
            logger.error(f"Error adding event: {e}")
            return {"success": False, "message": str(e)}

    def find_free_slots(
        self, date: datetime, duration_minutes: int = 60
    ) -> List[Dict[str, str]]:
        """
        Find free time slots on a given date.

        Args:
            date: Date to check
            duration_minutes: Required duration in minutes

        Returns:
            List of free time slots
        """
        if not self.service:
            self.authenticate()

        try:
            # Get events for the day
            day_start = date.replace(hour=8, minute=0, second=0).isoformat() + 'Z'
            day_end = date.replace(hour=20, minute=0, second=0).isoformat() + 'Z'

            events_result = self.service.events().list(
                calendarId=self.calendar_id,
                timeMin=day_start,
                timeMax=day_end,
                singleEvents=True,
                orderBy='startTime'
            ).execute()

            events = events_result.get('items', [])

            # Find gaps between events
            free_slots = []
            current_time = datetime.fromisoformat(day_start.replace('Z', '+00:00'))
            end_time = datetime.fromisoformat(day_end.replace('Z', '+00:00'))

            for event in events:
                event_start = datetime.fromisoformat(
                    event['start'].get('dateTime', event['start'].get('date')).replace('Z', '+00:00')
                )

                # Check if there's a gap
                gap_duration = (event_start - current_time).total_seconds() / 60

                if gap_duration >= duration_minutes:
                    free_slots.append({
                        "start": current_time.strftime("%I:%M %p"),
                        "end": event_start.strftime("%I:%M %p"),
                        "duration": f"{int(gap_duration)} minutes",
                    })

                # Move to end of current event
                event_end = datetime.fromisoformat(
                    event['end'].get('dateTime', event['end'].get('date')).replace('Z', '+00:00')
                )
                current_time = max(current_time, event_end)

            # Check remaining time until end of day
            remaining_duration = (end_time - current_time).total_seconds() / 60
            if remaining_duration >= duration_minutes:
                free_slots.append({
                    "start": current_time.strftime("%I:%M %p"),
                    "end": end_time.strftime("%I:%M %p"),
                    "duration": f"{int(remaining_duration)} minutes",
                })

            return free_slots

        except Exception as e:
            logger.error(f"Error finding free slots: {e}")
            return []

    def _calculate_duration(self, event: Dict[str, Any]) -> str:
        """Calculate event duration."""
        try:
            start_str = event['start'].get('dateTime', event['start'].get('date'))
            end_str = event['end'].get('dateTime', event['end'].get('date'))

            start = datetime.fromisoformat(start_str.replace('Z', '+00:00'))
            end = datetime.fromisoformat(end_str.replace('Z', '+00:00'))

            duration = (end - start).total_seconds() / 60

            if duration < 60:
                return f"{int(duration)} min"
            else:
                hours = int(duration / 60)
                minutes = int(duration % 60)
                return f"{hours}h {minutes}m" if minutes > 0 else f"{hours}h"

        except Exception:
            return "Unknown"

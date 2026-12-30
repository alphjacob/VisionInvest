from datetime import datetime
from investigation.models import InvestigationSession


class SessionManager:

    def __init__(self):
        self.sessions = {}

    def start_session(self, investigator_name):
        investigator_name = investigator_name.strip()

        if not investigator_name:
            raise ValueError("Investigator name is required.")

        for session in self.sessions.values():
            if (
                session.investigator_name.casefold()
                == investigator_name.casefold()
                and session.is_active
            ):
                raise ValueError("Investigator already has an active session.")

        session = InvestigationSession(
            investigator_name=investigator_name
        )

        self.sessions[session.session_id] = session

        return session

    def get_session(self, session_id):
        session = self.sessions.get(session_id)

        if session is None:
            raise ValueError("Session not found.")

        return session

    def end_session(self, session_id):
        session = self.get_session(session_id)

        if not session.is_active:
            raise ValueError("Session already closed.")

        session.end_time = datetime.now().astimezone()
        session.is_active = False

        return session

    def get_active_sessions(self):
        return [
            session for session in self.sessions.values()
            if session.is_active
        ]

    def get_all_sessions(self):
        return list(self.sessions.values())
from investigation.session_manager import SessionManager


manager = SessionManager()

print("\nVISIONINVEST - Investigation Session Management")
print("=" * 55)

name = input("Enter investigator name: ")

try:
    session = manager.start_session(name)

    print("\nInvestigation session started successfully!")
    print(f"Session ID: {session.session_id}")
    print(f"Investigator: {session.investigator_name}")
    print(f"Start Time: {session.start_time}")
    print(f"Active: {session.is_active}")

    print("\nINVESTIGATOR MODE ACTIVE")

    print(f"Active Sessions: {len(manager.get_active_sessions())}")

    input("\nPress Enter to end the investigation session...")

    closed_session = manager.end_session(session.session_id)

    print("\nInvestigation session closed successfully!")
    print(f"End Time: {closed_session.end_time}")
    print(f"Active: {closed_session.is_active}")

    duration = closed_session.end_time - closed_session.start_time

    print(f"Session Duration: {duration}")
    print(f"Active Sessions: {len(manager.get_active_sessions())}")

except ValueError as error:
    print(f"Error: {error}")
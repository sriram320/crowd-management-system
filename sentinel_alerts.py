# sentinel_alerts.py
"""
Alerting logic for Project Sentinel.
Integrates with AWS SES for detailed emails and AWS SNS for urgent dispatcher/volunteer notifications.
"""
import boto3
import os
import time
from datetime import datetime
from dotenv import load_dotenv
import volunteer_db

load_dotenv()

# AWS Configuration
AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
AWS_DEFAULT_REGION = os.getenv("AWS_DEFAULT_REGION", "ap-south-1")
SES_SENDER_EMAIL = os.getenv("SES_SENDER_EMAIL")
SES_RECIPIENT_EMAIL = os.getenv("SES_RECIPIENT_EMAIL")
SNS_TOPIC_ARN = os.getenv("SNS_TOPIC_ARN")

# Initialize AWS clients
try:
    _ses = boto3.client(
        'ses',
        region_name=AWS_DEFAULT_REGION,
        aws_access_key_id=AWS_ACCESS_KEY_ID,
        aws_secret_access_key=AWS_SECRET_ACCESS_KEY
    )
    _sns = boto3.client(
        'sns',
        region_name=AWS_DEFAULT_REGION,
        aws_access_key_id=AWS_ACCESS_KEY_ID,
        aws_secret_access_key=AWS_SECRET_ACCESS_KEY
    )
except Exception as e:
    print(f"[AWS] Error initializing clients: {e}")
    _ses = None
    _sns = None

# Alert configuration
alert_cooldown = {}     # key -> timestamp
COOLDOWN_SECS  = 600    # 10 minute interval
DENSITY_THRESH = 0.75   # 75% capacity triggers alert
MAX_PER_ZONE   = 20     # Assumed max capacity for scoring

def resolve_zone(cam_id):
    """Resets the cooldown for a zone, allowing new alerts to be sent."""
    keys_to_del = [k for k in alert_cooldown.keys() if k.startswith(cam_id)]
    for k in keys_to_del:
        del alert_cooldown[k]
    print(f"[Alerts] Zone {cam_id} marked as RESOLVED.")

def send_crowd_alert(zone_name, density_score, person_count, is_critical=False):
    print(f"[Alerts] Attempting to send { 'CRITICAL' if is_critical else 'WARNING' } alert for {zone_name}...")
    if not _ses:
        print(f"[Alerts] AWS Clients not initialized. Mocking alert.")
        return

    subject = f"[SENTINEL {'CRITICAL' if is_critical else 'WARNING'}] {zone_name}"
    body = f"""
=== CROWD DENSITY {'CRITICAL' if is_critical else 'WARNING'} ===

Zone      : {zone_name}
People    : {person_count} detected
Time      : {datetime.now().strftime('%H:%M:%S')}

{'URGENT: Backup required immediately!' if is_critical else 'Attention: Zone is reaching capacity.'}

-- Sentinel Crowd Management System
"""
    # 1. Send Email via SES (Independent Block)
    try:
        print(f"[Alerts] Sending SES Email to {SES_RECIPIENT_EMAIL}...")
        _ses.send_email(
            Source=SES_SENDER_EMAIL,
            Destination={'ToAddresses': [SES_RECIPIENT_EMAIL]},
            Message={
                'Subject': {'Data': subject},
                'Body': {'Text': {'Data': body}}
            }
        )
        print(f"[Alerts] SES Email sent successfully.")
    except Exception as e:
        print(f"[Alerts] SES ERROR: {e}")

    # 2. Send SNS Alert (Independent Block)
    try:
        if is_critical and _sns and SNS_TOPIC_ARN:
            print(f"[Alerts] Publishing to SNS Topic: {SNS_TOPIC_ARN}...")
            _sns.publish(
                TopicArn=SNS_TOPIC_ARN,
                Subject=f"CRITICAL: {zone_name}",
                Message=f"SENTINEL CRITICAL ALERT! Location: {zone_name}. Person count reached critical levels ({person_count}). SEND BACKUP IMMEDIATELY."
            )
            print(f"[Alerts] SNS Publish successful.")
    except Exception as e:
        print(f"[Alerts] SNS ERROR: {e}")

def send_dispatch_order(volunteer_name, zone_name, task_detail):
    print(f"[Alerts] Dispatching {volunteer_name} to {zone_name}...")
    if not _ses:
        print(f"[Alerts] AWS Clients not initialized. Mocking dispatch.")
        return

    subject = f"[SENTINEL DISPATCH] Mission for {volunteer_name}"
    body = f"""
=== DISPATCH ORDER ===

Volunteer : {volunteer_name}
Location  : {zone_name}
Task      : {task_detail}
Time      : {datetime.now().strftime('%H:%M:%S')}

Please acknowledge via the dashboard once on site.

-- Sentinel Crowd Management System
"""
    # 1. Email via SES (Independent)
    try:
        _ses.send_email(
            Source=SES_SENDER_EMAIL,
            Destination={'ToAddresses': [SES_RECIPIENT_EMAIL]},
            Message={
                'Subject': {'Data': subject},
                'Body': {'Text': {'Data': body}}
            }
        )
        print(f"[Alerts] Dispatch Email sent.")
    except Exception as e:
        print(f"[Alerts] Dispatch SES ERROR: {e}")

    # 2. Urgent Alert via SNS (Independent)
    try:
        if _sns and SNS_TOPIC_ARN:
            _sns.publish(
                TopicArn=SNS_TOPIC_ARN,
                Subject=f"DISPATCH: {volunteer_name}",
                Message=f"SENTINEL DISPATCH! {volunteer_name}, proceed to {zone_name} immediately. Task: {task_detail}"
            )
            print(f"[Alerts] Dispatch SNS sent.")
    except Exception as e:
        print(f"[Alerts] Dispatch SNS ERROR: {e}")

def send_escalation(zone_name, msg="No volunteers available"):
    if not _ses: return
    subject = f"[SENTINEL ESCALATION] {zone_name} - {msg}"
    body = f"""
=== ESCALATION NOTICE ===

Zone    : {zone_name}
Issue   : {msg}
Time    : {datetime.now().strftime('%H:%M:%S')}

Manual intervention required. All volunteers are currently deployed.

-- Sentinel Crowd Management System
"""
    try:
        _ses.send_email(
            Source=SES_SENDER_EMAIL,
            Destination={'ToAddresses': [SES_RECIPIENT_EMAIL]},
            Message={
                'Subject': {'Data': subject},
                'Body': {'Text': {'Data': body}}
            }
        )
    except Exception as e:
        print(f"[SES] Error publishing escalation: {e}")

def check_and_alert(all_zone_counts):
    """
    Evaluates current person counts and triggers SNS alerts/dispatches if thresholds are met.
    """
    try:
        from server import THRESHOLDS
        WARN_VAL = THRESHOLDS.get("warning", 5)
        CRIT_VAL = THRESHOLDS.get("critical", 15)
    except Exception:
        WARN_VAL, CRIT_VAL = 5, 15

    now = time.time()
    # Debug: Print current status for monitoring
    print(f"[Alerts] Evaluating counts: {all_zone_counts} | Thresholds: WARN={WARN_VAL}, CRIT={CRIT_VAL}")
    
    for cam_id, person_count in all_zone_counts.items():
        if person_count < WARN_VAL:
            continue

        # Separate cooldowns for Warn and Crit
        last_warn = alert_cooldown.get(f"{cam_id}_warn", 0)
        last_crit = alert_cooldown.get(f"{cam_id}_crit", 0)
        
        is_crit = person_count >= CRIT_VAL
        
        if is_crit:
            if now - last_crit < COOLDOWN_SECS:
                continue
            alert_cooldown[f"{cam_id}_crit"] = now
        else:
            if now - last_warn < COOLDOWN_SECS:
                continue
            alert_cooldown[f"{cam_id}_warn"] = now

        # Trigger alert
        # 1. Attempt auto-assignment if critical
        if is_crit:
            zone_id = 2 if "Stage" in cam_id else 3
            result = volunteer_db.assign_volunteer(zone_id, cam_id, f"CRITICAL Density ({person_count} pax)")
            
            if result:
                vol_id, vol_name = result
                send_dispatch_order(vol_name, cam_id, f"CRITICAL at {cam_id} - SEND BACKUP")
            else:
                send_escalation(cam_id, "CRITICAL: No available volunteers!")
            
        # 2. Always send the density warning/critical alert to organizers
        send_crowd_alert(cam_id, person_count, person_count, is_critical=is_crit)

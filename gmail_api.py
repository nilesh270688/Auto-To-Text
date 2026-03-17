from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
import imaplib
import email
from email.header import decode_header
import os

app = FastAPI()

# Gmail credentials
GMAIL_USER = "cloverinfotch2025@gmail.com"
GMAIL_APP_PASSWORD = os.environ.get("GMAIL_APP_PASSWORD", "tgij ybko cjwl vnff")

def decode_mime_words(s):
    """Decode MIME encoded strings"""
    decoded_fragments = decode_header(s)
    return ''.join(
        str(fragment, encoding or 'utf-8') if isinstance(fragment, bytes) else str(fragment)
        for fragment, encoding in decoded_fragments
    )

@app.get("/fetch-emails")
def fetch_emails():
    """Fetch latest 10 emails from Gmail"""
    
    if not GMAIL_APP_PASSWORD:
        raise HTTPException(status_code=500, detail="Gmail app password not configured")
    
    try:
        # Connect to Gmail IMAP server
        mail = imaplib.IMAP4_SSL("imap.gmail.com")
        mail.login(GMAIL_USER, GMAIL_APP_PASSWORD)
        
        # Select inbox
        mail.select("inbox")
        
        # Search for all emails
        status, messages = mail.search(None, "ALL")
        
        if status != "OK":
            raise HTTPException(status_code=500, detail="Failed to fetch emails")
        
        # Get list of email IDs
        email_ids = messages[0].split()
        
        # Get latest 10 emails
        latest_email_ids = email_ids[-10:] if len(email_ids) >= 10 else email_ids
        latest_email_ids.reverse()  # Most recent first
        
        emails_list = []
        
        for email_id in latest_email_ids:
            # Fetch email by ID
            status, msg_data = mail.fetch(email_id, "(RFC822)")
            
            if status != "OK":
                continue
            
            # Parse email content
            for response_part in msg_data:
                if isinstance(response_part, tuple):
                    msg = email.message_from_bytes(response_part[1])
                    
                    # Decode subject
                    subject = decode_mime_words(msg["Subject"]) if msg["Subject"] else "No Subject"
                    
                    # Get sender
                    sender = decode_mime_words(msg["From"]) if msg["From"] else "Unknown"
                    
                    # Get date
                    date = msg["Date"] if msg["Date"] else "Unknown"
                    
                    emails_list.append({
                        "subject": subject,
                        "sender": sender,
                        "date": date
                    })
        
        # Close connection
        mail.close()
        mail.logout()
        
        return JSONResponse(content={
            "status": "success",
            "count": len(emails_list),
            "emails": emails_list
        })
    
    except imaplib.IMAP4.error as e:
        raise HTTPException(status_code=401, detail=f"IMAP authentication failed: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching emails: {str(e)}")

@app.get("/")
def root():
    return {"message": "Gmail Email Fetcher API", "endpoint": "/fetch-emails"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8085)

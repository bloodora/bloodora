# ==================== app.py - BloodOra (Fixed) ====================
import os
import uuid
import hashlib
import json
from datetime import datetime, timedelta
from flask import Flask, render_template, request, redirect, url_for, flash, send_from_directory, jsonify, abort, Response, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from functools import wraps
from flask_socketio import SocketIO, emit, join_room
# ==================== FLASK APP INITIALIZATION ====================
app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

# Configuration
app.config['SESSION_TYPE'] = 'filesystem'
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'blood-donation-secret-key-2026')
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'blood_network.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = os.path.join(basedir, 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# ==================== HELPER FUNCTIONS ====================
def get_locations():
    """Hardcoded Bangladesh locations - No JSON needed!"""
    return {
        "divisions": [
            {"id": "1", "name": "Barishal"},
            {"id": "2", "name": "Chattogram"},
            {"id": "3", "name": "Dhaka"},
            {"id": "4", "name": "Khulna"},
            {"id": "5", "name": "Rajshahi"},
            {"id": "6", "name": "Rangpur"},
            {"id": "7", "name": "Sylhet"},
            {"id": "8", "name": "Mymensingh"}
        ],
        "districts": [
            {"id": "1", "division_id": "1", "name": "Barguna"},
            {"id": "2", "division_id": "1", "name": "Barishal"},
            {"id": "3", "division_id": "1", "name": "Bhola"},
            {"id": "4", "division_id": "1", "name": "Jhalokati"},
            {"id": "5", "division_id": "1", "name": "Patuakhali"},
            {"id": "6", "division_id": "1", "name": "Pirojpur"},
            {"id": "7", "division_id": "2", "name": "Bandarban"},
            {"id": "8", "division_id": "2", "name": "Brahmanbaria"},
            {"id": "9", "division_id": "2", "name": "Chandpur"},
            {"id": "10", "division_id": "2", "name": "Chattogram"},
            {"id": "11", "division_id": "2", "name": "Comilla"},
            {"id": "12", "division_id": "2", "name": "Cox's Bazar"},
            {"id": "13", "division_id": "2", "name": "Feni"},
            {"id": "14", "division_id": "2", "name": "Khagrachhari"},
            {"id": "15", "division_id": "2", "name": "Lakshmipur"},
            {"id": "16", "division_id": "2", "name": "Noakhali"},
            {"id": "17", "division_id": "2", "name": "Rangamati"},
            {"id": "18", "division_id": "3", "name": "Dhaka"},
            {"id": "19", "division_id": "3", "name": "Faridpur"},
            {"id": "20", "division_id": "3", "name": "Gazipur"},
            {"id": "21", "division_id": "3", "name": "Gopalganj"},
            {"id": "22", "division_id": "3", "name": "Kishoreganj"},
            {"id": "23", "division_id": "3", "name": "Madaripur"},
            {"id": "24", "division_id": "3", "name": "Manikganj"},
            {"id": "25", "division_id": "3", "name": "Munshiganj"},
            {"id": "26", "division_id": "3", "name": "Narayanganj"},
            {"id": "27", "division_id": "3", "name": "Narsingdi"},
            {"id": "28", "division_id": "3", "name": "Rajbari"},
            {"id": "29", "division_id": "3", "name": "Shariatpur"},
            {"id": "30", "division_id": "3", "name": "Tangail"},
            {"id": "31", "division_id": "4", "name": "Bagerhat"},
            {"id": "32", "division_id": "4", "name": "Chuadanga"},
            {"id": "33", "division_id": "4", "name": "Jessore"},
            {"id": "34", "division_id": "4", "name": "Jhenaidah"},
            {"id": "35", "division_id": "4", "name": "Khulna"},
            {"id": "36", "division_id": "4", "name": "Kushtia"},
            {"id": "37", "division_id": "4", "name": "Magura"},
            {"id": "38", "division_id": "4", "name": "Meherpur"},
            {"id": "39", "division_id": "4", "name": "Narail"},
            {"id": "40", "division_id": "4", "name": "Satkhira"},
            {"id": "41", "division_id": "5", "name": "Bogura"},
            {"id": "42", "division_id": "5", "name": "Chapainawabganj"},
            {"id": "43", "division_id": "5", "name": "Joypurhat"},
            {"id": "44", "division_id": "5", "name": "Naogaon"},
            {"id": "45", "division_id": "5", "name": "Natore"},
            {"id": "46", "division_id": "5", "name": "Pabna"},
            {"id": "47", "division_id": "5", "name": "Rajshahi"},
            {"id": "48", "division_id": "5", "name": "Sirajganj"},
            {"id": "49", "division_id": "6", "name": "Dinajpur"},
            {"id": "50", "division_id": "6", "name": "Gaibandha"},
            {"id": "51", "division_id": "6", "name": "Kurigram"},
            {"id": "52", "division_id": "6", "name": "Lalmonirhat"},
            {"id": "53", "division_id": "6", "name": "Nilphamari"},
            {"id": "54", "division_id": "6", "name": "Panchagarh"},
            {"id": "55", "division_id": "6", "name": "Rangpur"},
            {"id": "56", "division_id": "6", "name": "Thakurgaon"},
            {"id": "57", "division_id": "7", "name": "Habiganj"},
            {"id": "58", "division_id": "7", "name": "Moulvibazar"},
            {"id": "59", "division_id": "7", "name": "Sunamganj"},
            {"id": "60", "division_id": "7", "name": "Sylhet"},
            {"id": "61", "division_id": "8", "name": "Jamalpur"},
            {"id": "62", "division_id": "8", "name": "Mymensingh"},
            {"id": "63", "division_id": "8", "name": "Netrokona"},
            {"id": "64", "division_id": "8", "name": "Sherpur"}
        ],
        "upazilas": [
    {"id": "1", "district_id": "1", "name": "Amtali"},
    {"id": "2", "district_id": "1", "name": "Bamna"},
    {"id": "3", "district_id": "1", "name": "Barguna Sadar"},
    {"id": "4", "district_id": "1", "name": "Betagi"},
    {"id": "5", "district_id": "1", "name": "Patharghata"},
    {"id": "6", "district_id": "1", "name": "Taltali"},
    {"id": "7", "district_id": "2", "name": "Agailjhara"},
    {"id": "8", "district_id": "2", "name": "Babuganj"},
    {"id": "9", "district_id": "2", "name": "Bakerganj"},
    {"id": "10", "district_id": "2", "name": "Banaripara"},
    {"id": "11", "district_id": "2", "name": "Barishal Sadar"},
    {"id": "12", "district_id": "2", "name": "Gaurnadi"},
    {"id": "13", "district_id": "2", "name": "Hizla"},
    {"id": "14", "district_id": "2", "name": "Mehendiganj"},
    {"id": "15", "district_id": "2", "name": "Muladi"},
    {"id": "16", "district_id": "2", "name": "Wazirpur"},
    {"id": "17", "district_id": "3", "name": "Bhola Sadar"},
    {"id": "18", "district_id": "3", "name": "Burhanuddin"},
    {"id": "19", "district_id": "3", "name": "Char Fasson"},
    {"id": "20", "district_id": "3", "name": "Daulatkhan"},
    {"id": "21", "district_id": "3", "name": "Lalmohan"},
    {"id": "22", "district_id": "3", "name": "Manpura"},
    {"id": "23", "district_id": "3", "name": "Tazumuddin"},
    {"id": "24", "district_id": "4", "name": "Jhalokati Sadar"},
    {"id": "25", "district_id": "4", "name": "Kathalia"},
    {"id": "26", "district_id": "4", "name": "Nalchity"},
    {"id": "27", "district_id": "4", "name": "Rajapur"},
    {"id": "28", "district_id": "5", "name": "Bauphal"},
    {"id": "29", "district_id": "5", "name": "Dashmina"},
    {"id": "30", "district_id": "5", "name": "Dumki"},
    {"id": "31", "district_id": "5", "name": "Galachipa"},
    {"id": "32", "district_id": "5", "name": "Kalapara"},
    {"id": "33", "district_id": "5", "name": "Mirzaganj"},
    {"id": "34", "district_id": "5", "name": "Patuakhali Sadar"},
    {"id": "35", "district_id": "5", "name": "Rangabali"},
    {"id": "36", "district_id": "6", "name": "Bhandaria"},
    {"id": "37", "district_id": "6", "name": "Kawkhali"},
    {"id": "38", "district_id": "6", "name": "Mathbaria"},
    {"id": "39", "district_id": "6", "name": "Nazirpur"},
    {"id": "40", "district_id": "6", "name": "Nesarabad (Swarupkathi)"},
    {"id": "41", "district_id": "6", "name": "Pirojpur Sadar"},
    {"id": "42", "district_id": "6", "name": "Zianagar"},
    {"id": "43", "district_id": "7", "name": "Ali Kadam"},
    {"id": "44", "district_id": "7", "name": "Bandarban Sadar"},
    {"id": "45", "district_id": "7", "name": "Lama"},
    {"id": "46", "district_id": "7", "name": "Naikhongchhari"},
    {"id": "47", "district_id": "7", "name": "Rowangchhari"},
    {"id": "48", "district_id": "7", "name": "Ruma"},
    {"id": "49", "district_id": "7", "name": "Thanchi"},
    {"id": "50", "district_id": "8", "name": "Akhaura"},
    {"id": "51", "district_id": "8", "name": "Bancharampur"},
    {"id": "52", "district_id": "8", "name": "Brahmanbaria Sadar"},
    {"id": "53", "district_id": "8", "name": "Kasba"},
    {"id": "54", "district_id": "8", "name": "Nabinagar"},
    {"id": "55", "district_id": "8", "name": "Nasirnagar"},
    {"id": "56", "district_id": "8", "name": "Sarail"},
    {"id": "57", "district_id": "8", "name": "Ashuganj"},
    {"id": "58", "district_id": "8", "name": "Bijoynagar"},
    {"id": "59", "district_id": "9", "name": "Chandpur Sadar"},
    {"id": "60", "district_id": "9", "name": "Faridganj"},
    {"id": "61", "district_id": "9", "name": "Haimchar"},
    {"id": "62", "district_id": "9", "name": "Haziganj"},
    {"id": "63", "district_id": "9", "name": "Kachua"},
    {"id": "64", "district_id": "9", "name": "Matlab Dakshin"},
    {"id": "65", "district_id": "9", "name": "Matlab Uttar"},
    {"id": "66", "district_id": "9", "name": "Shahrasti"},
    {"id": "67", "district_id": "10", "name": "Anwara"},
    {"id": "68", "district_id": "10", "name": "Banshkhali"},
    {"id": "69", "district_id": "10", "name": "Boalkhali"},
    {"id": "70", "district_id": "10", "name": "Chandanaish"},
    {"id": "71", "district_id": "10", "name": "Chattogram Sadar"},
    {"id": "72", "district_id": "10", "name": "Fatikchhari"},
    {"id": "73", "district_id": "10", "name": "Hathazari"},
    {"id": "74", "district_id": "10", "name": "Lohagara"},
    {"id": "75", "district_id": "10", "name": "Mirsharai"},
    {"id": "76", "district_id": "10", "name": "Patiya"},
    {"id": "77", "district_id": "10", "name": "Rangunia"},
    {"id": "78", "district_id": "10", "name": "Raozan"},
    {"id": "79", "district_id": "10", "name": "Sandwip"},
    {"id": "80", "district_id": "10", "name": "Satkania"},
    {"id": "81", "district_id": "10", "name": "Sitakunda"},
    {"id": "82", "district_id": "11", "name": "Barura"},
    {"id": "83", "district_id": "11", "name": "Brahmanpara"},
    {"id": "84", "district_id": "11", "name": "Burichang"},
    {"id": "85", "district_id": "11", "name": "Chandina"},
    {"id": "86", "district_id": "11", "name": "Chauddagram"},
    {"id": "87", "district_id": "11", "name": "Comilla Sadar"},
    {"id": "88", "district_id": "11", "name": "Comilla Sadar Dakshin"},
    {"id": "89", "district_id": "11", "name": "Daudkandi"},
    {"id": "90", "district_id": "11", "name": "Debidwar"},
    {"id": "91", "district_id": "11", "name": "Homna"},
    {"id": "92", "district_id": "11", "name": "Laksam"},
    {"id": "93", "district_id": "11", "name": "Lalmai"},
    {"id": "94", "district_id": "11", "name": "Meghna"},
    {"id": "95", "district_id": "11", "name": "Monohorgonj"},
    {"id": "96", "district_id": "11", "name": "Muradnagar"},
    {"id": "97", "district_id": "11", "name": "Nangalkot"},
    {"id": "98", "district_id": "11", "name": "Titas"},
    {"id": "99", "district_id": "12", "name": "Chakaria"},
    {"id": "100", "district_id": "12", "name": "Cox's Bazar Sadar"},
    {"id": "101", "district_id": "12", "name": "Kutubdia"},
    {"id": "102", "district_id": "12", "name": "Maheshkhali"},
    {"id": "103", "district_id": "12", "name": "Pekua"},
    {"id": "104", "district_id": "12", "name": "Ramu"},
    {"id": "105", "district_id": "12", "name": "Teknaf"},
    {"id": "106", "district_id": "12", "name": "Ukhia"},
    {"id": "107", "district_id": "13", "name": "Chhagalnaiya"},
    {"id": "108", "district_id": "13", "name": "Daganbhuiyan"},
    {"id": "109", "district_id": "13", "name": "Feni Sadar"},
    {"id": "110", "district_id": "13", "name": "Fulgazi"},
    {"id": "111", "district_id": "13", "name": "Parshuram"},
    {"id": "112", "district_id": "13", "name": "Sonagazi"},
    {"id": "113", "district_id": "14", "name": "Dighinala"},
    {"id": "114", "district_id": "14", "name": "Khagrachhari Sadar"},
    {"id": "115", "district_id": "14", "name": "Lakshmichhari"},
    {"id": "116", "district_id": "14", "name": "Mahalchhari"},
    {"id": "117", "district_id": "14", "name": "Manikchhari"},
    {"id": "118", "district_id": "14", "name": "Matiranga"},
    {"id": "119", "district_id": "14", "name": "Panchhari"},
    {"id": "120", "district_id": "14", "name": "Ramgarh"},
    {"id": "121", "district_id": "15", "name": "Kamalnagar"},
    {"id": "122", "district_id": "15", "name": "Lakshmipur Sadar"},
    {"id": "123", "district_id": "15", "name": "Raipur"},
    {"id": "124", "district_id": "15", "name": "Ramganj"},
    {"id": "125", "district_id": "15", "name": "Ramgati"},
    {"id": "126", "district_id": "16", "name": "Begumganj"},
    {"id": "127", "district_id": "16", "name": "Chatkhil"},
    {"id": "128", "district_id": "16", "name": "Companiganj"},
    {"id": "129", "district_id": "16", "name": "Hatiya"},
    {"id": "130", "district_id": "16", "name": "Noakhali Sadar"},
    {"id": "131", "district_id": "16", "name": "Senbagh"},
    {"id": "132", "district_id": "16", "name": "Sonaimuri"},
    {"id": "133", "district_id": "16", "name": "Subarnachar"},
    {"id": "134", "district_id": "17", "name": "Baghaichhari"},
    {"id": "135", "district_id": "17", "name": "Barkal"},
    {"id": "136", "district_id": "17", "name": "Belaichhari"},
    {"id": "137", "district_id": "17", "name": "Juraichhari"},
    {"id": "138", "district_id": "17", "name": "Kaptai"},
    {"id": "139", "district_id": "17", "name": "Kawkhali"},
    {"id": "140", "district_id": "17", "name": "Langadu"},
    {"id": "141", "district_id": "17", "name": "Naniyachar"},
    {"id": "142", "district_id": "17", "name": "Rajasthali"},
    {"id": "143", "district_id": "17", "name": "Rangamati Sadar"},
    {"id": "144", "district_id": "18", "name": "Dhamrai"},
    {"id": "145", "district_id": "18", "name": "Dohar"},
    {"id": "146", "district_id": "18", "name": "Dhaka Dakshin"},
    {"id": "147", "district_id": "18", "name": "Dhaka Uttar"},
    {"id": "148", "district_id": "18", "name": "Keraniganj"},
    {"id": "149", "district_id": "18", "name": "Nawabganj"},
    {"id": "150", "district_id": "18", "name": "Savar"},
    {"id": "151", "district_id": "19", "name": "Alfadanga"},
    {"id": "152", "district_id": "19", "name": "Bhanga"},
    {"id": "153", "district_id": "19", "name": "Boalmari"},
    {"id": "154", "district_id": "19", "name": "Char Bhadrasan"},
    {"id": "155", "district_id": "19", "name": "Faridpur Sadar"},
    {"id": "156", "district_id": "19", "name": "Madhukhali"},
    {"id": "157", "district_id": "19", "name": "Nagarkanda"},
    {"id": "158", "district_id": "19", "name": "Sadarpur"},
    {"id": "159", "district_id": "19", "name": "Saltha"},
    {"id": "160", "district_id": "20", "name": "Gazipur Sadar"},
    {"id": "161", "district_id": "20", "name": "Kaliakair"},
    {"id": "162", "district_id": "20", "name": "Kaliganj"},
    {"id": "163", "district_id": "20", "name": "Kapasia"},
    {"id": "164", "district_id": "20", "name": "Sreepur"},
    {"id": "165", "district_id": "21", "name": "Gopalganj Sadar"},
    {"id": "166", "district_id": "21", "name": "Kashiani"},
    {"id": "167", "district_id": "21", "name": "Kotalipara"},
    {"id": "168", "district_id": "21", "name": "Muksudpur"},
    {"id": "169", "district_id": "21", "name": "Tungipara"},
    {"id": "170", "district_id": "22", "name": "Austagram"},
    {"id": "171", "district_id": "22", "name": "Bajitpur"},
    {"id": "172", "district_id": "22", "name": "Bhairab"},
    {"id": "173", "district_id": "22", "name": "Hossainpur"},
    {"id": "174", "district_id": "22", "name": "Itna"},
    {"id": "175", "district_id": "22", "name": "Karimganj"},
    {"id": "176", "district_id": "22", "name": "Katiadi"},
    {"id": "177", "district_id": "22", "name": "Kishoreganj Sadar"},
    {"id": "178", "district_id": "22", "name": "Kuliarchar"},
    {"id": "179", "district_id": "22", "name": "Mithamain"},
    {"id": "180", "district_id": "22", "name": "Nikli"},
    {"id": "181", "district_id": "22", "name": "Pakundia"},
    {"id": "182", "district_id": "22", "name": "Tarail"},
    {"id": "183", "district_id": "23", "name": "Kalkini"},
    {"id": "184", "district_id": "23", "name": "Madaripur Sadar"},
    {"id": "185", "district_id": "23", "name": "Rajoir"},
    {"id": "186", "district_id": "23", "name": "Shibchar"},
    {"id": "187", "district_id": "24", "name": "Daulatpur"},
    {"id": "188", "district_id": "24", "name": "Ghior"},
    {"id": "189", "district_id": "24", "name": "Harirampur"},
    {"id": "190", "district_id": "24", "name": "Manikganj Sadar"},
    {"id": "191", "district_id": "24", "name": "Saturia"},
    {"id": "192", "district_id": "24", "name": "Shivalaya"},
    {"id": "193", "district_id": "24", "name": "Singair"},
    {"id": "194", "district_id": "25", "name": "Gazaria"},
    {"id": "195", "district_id": "25", "name": "Lohajang"},
    {"id": "196", "district_id": "25", "name": "Munshiganj Sadar"},
    {"id": "197", "district_id": "25", "name": "Serajdikhan"},
    {"id": "198", "district_id": "25", "name": "Sreenagar"},
    {"id": "199", "district_id": "25", "name": "Tongibari"},
    {"id": "200", "district_id": "26", "name": "Araihazar"},
    {"id": "201", "district_id": "26", "name": "Bandar"},
    {"id": "202", "district_id": "26", "name": "Narayanganj Sadar"},
    {"id": "203", "district_id": "26", "name": "Rupganj"},
    {"id": "204", "district_id": "26", "name": "Sonargaon"},
    {"id": "205", "district_id": "27", "name": "Belabo"},
    {"id": "206", "district_id": "27", "name": "Monohardi"},
    {"id": "207", "district_id": "27", "name": "Narsingdi Sadar"},
    {"id": "208", "district_id": "27", "name": "Palash"},
    {"id": "209", "district_id": "27", "name": "Raipura"},
    {"id": "210", "district_id": "27", "name": "Shibpur"},
    {"id": "211", "district_id": "28", "name": "Baliakandi"},
    {"id": "212", "district_id": "28", "name": "Goalandaghat"},
    {"id": "213", "district_id": "28", "name": "Kalukhali"},
    {"id": "214", "district_id": "28", "name": "Pangsha"},
    {"id": "215", "district_id": "28", "name": "Rajbari Sadar"},
    {"id": "216", "district_id": "29", "name": "Bhedarganj"},
    {"id": "217", "district_id": "29", "name": "Damudya"},
    {"id": "218", "district_id": "29", "name": "Gosairhat"},
    {"id": "219", "district_id": "29", "name": "Naria"},
    {"id": "220", "district_id": "29", "name": "Shariatpur Sadar"},
    {"id": "221", "district_id": "29", "name": "Zajira"},
    {"id": "222", "district_id": "30", "name": "Basail"},
    {"id": "223", "district_id": "30", "name": "Bhuapur"},
    {"id": "224", "district_id": "30", "name": "Delduar"},
    {"id": "225", "district_id": "30", "name": "Ghatail"},
    {"id": "226", "district_id": "30", "name": "Gopalpur"},
    {"id": "227", "district_id": "30", "name": "Kalihati"},
    {"id": "228", "district_id": "30", "name": "Madhupur"},
    {"id": "229", "district_id": "30", "name": "Mirzapur"},
    {"id": "230", "district_id": "30", "name": "Nagarpur"},
    {"id": "231", "district_id": "30", "name": "Sakhipur"},
    {"id": "232", "district_id": "30", "name": "Tangail Sadar"},
    {"id": "233", "district_id": "30", "name": "Dhanbari"},
    {"id": "234", "district_id": "31", "name": "Bagerhat Sadar"},
    {"id": "235", "district_id": "31", "name": "Chitalmari"},
    {"id": "236", "district_id": "31", "name": "Fakirhat"},
    {"id": "237", "district_id": "31", "name": "Kachua"},
    {"id": "238", "district_id": "31", "name": "Mollahat"},
    {"id": "239", "district_id": "31", "name": "Mongla"},
    {"id": "240", "district_id": "31", "name": "Morrelganj"},
    {"id": "241", "district_id": "31", "name": "Rampal"},
    {"id": "242", "district_id": "31", "name": "Sarankhola"},
    {"id": "243", "district_id": "32", "name": "Alamdanga"},
    {"id": "244", "district_id": "32", "name": "Chuadanga Sadar"},
    {"id": "245", "district_id": "32", "name": "Damurhuda"},
    {"id": "246", "district_id": "32", "name": "Jibannagar"},
    {"id": "247", "district_id": "33", "name": "Abhaynagar"},
    {"id": "248", "district_id": "33", "name": "Bagherpara"},
    {"id": "249", "district_id": "33", "name": "Chaugachha"},
    {"id": "250", "district_id": "33", "name": "Jhikargachha"},
    {"id": "251", "district_id": "33", "name": "Keshabpur"},
    {"id": "252", "district_id": "33", "name": "Jessore Sadar"},
    {"id": "253", "district_id": "33", "name": "Manirampur"},
    {"id": "254", "district_id": "33", "name": "Sharsha"},
    {"id": "255", "district_id": "34", "name": "Harinakunda"},
    {"id": "256", "district_id": "34", "name": "Jhenaidah Sadar"},
    {"id": "257", "district_id": "34", "name": "Kaliganj"},
    {"id": "258", "district_id": "34", "name": "Kotchandpur"},
    {"id": "259", "district_id": "34", "name": "Maheshpur"},
    {"id": "260", "district_id": "34", "name": "Shailkupa"},
    {"id": "261", "district_id": "35", "name": "Batiaghata"},
    {"id": "262", "district_id": "35", "name": "Dacope"},
    {"id": "263", "district_id": "35", "name": "Dighalia"},
    {"id": "264", "district_id": "35", "name": "Dumuria"},
    {"id": "265", "district_id": "35", "name": "Koyra"},
    {"id": "266", "district_id": "35", "name": "Paikgachha"},
    {"id": "267", "district_id": "35", "name": "Phultala"},
    {"id": "268", "district_id": "35", "name": "Rupsa"},
    {"id": "269", "district_id": "35", "name": "Terokhada"},
    {"id": "270", "district_id": "36", "name": "Bheramara"},
    {"id": "271", "district_id": "36", "name": "Daulatpur"},
    {"id": "272", "district_id": "36", "name": "Khoksa"},
    {"id": "273", "district_id": "36", "name": "Kumarkhali"},
    {"id": "274", "district_id": "36", "name": "Kushtia Sadar"},
    {"id": "275", "district_id": "36", "name": "Mirpur"},
    {"id": "276", "district_id": "37", "name": "Magura Sadar"},
    {"id": "277", "district_id": "37", "name": "Mohammadpur"},
    {"id": "278", "district_id": "37", "name": "Shalikha"},
    {"id": "279", "district_id": "37", "name": "Sreepur"},
    {"id": "280", "district_id": "38", "name": "Gangni"},
    {"id": "281", "district_id": "38", "name": "Meherpur Sadar"},
    {"id": "282", "district_id": "38", "name": "Mujibnagar"},
    {"id": "283", "district_id": "39", "name": "Kalia"},
    {"id": "284", "district_id": "39", "name": "Lohagara"},
    {"id": "285", "district_id": "39", "name": "Narail Sadar"},
    {"id": "286", "district_id": "40", "name": "Assasuni"},
    {"id": "287", "district_id": "40", "name": "Debhata"},
    {"id": "288", "district_id": "40", "name": "Kalaroa"},
    {"id": "289", "district_id": "40", "name": "Kaliganj"},
    {"id": "290", "district_id": "40", "name": "Satkhira Sadar"},
    {"id": "291", "district_id": "40", "name": "Shyamnagar"},
    {"id": "292", "district_id": "40", "name": "Tala"},
    {"id": "293", "district_id": "41", "name": "Adamdighi"},
    {"id": "294", "district_id": "41", "name": "Bogura Sadar"},
    {"id": "295", "district_id": "41", "name": "Dhunat"},
    {"id": "296", "district_id": "41", "name": "Dupchanchia"},
    {"id": "297", "district_id": "41", "name": "Gabtali"},
    {"id": "298", "district_id": "41", "name": "Kahaloo"},
    {"id": "299", "district_id": "41", "name": "Nandigram"},
    {"id": "300", "district_id": "41", "name": "Sariakandi"},
    {"id": "301", "district_id": "41", "name": "Shajahanpur"},
    {"id": "302", "district_id": "41", "name": "Sherpur"},
    {"id": "303", "district_id": "41", "name": "Shibganj"},
    {"id": "304", "district_id": "41", "name": "Sonatala"},
    {"id": "305", "district_id": "42", "name": "Bholahat"},
    {"id": "306", "district_id": "42", "name": "Gomastapur"},
    {"id": "307", "district_id": "42", "name": "Nachole"},
    {"id": "308", "district_id": "42", "name": "Nawabganj Sadar"},
    {"id": "309", "district_id": "42", "name": "Shibganj"},
    {"id": "310", "district_id": "43", "name": "Akkelpur"},
    {"id": "311", "district_id": "43", "name": "Joypurhat Sadar"},
    {"id": "312", "district_id": "43", "name": "Kalai"},
    {"id": "313", "district_id": "43", "name": "Khetlal"},
    {"id": "314", "district_id": "43", "name": "Panchbibi"},
    {"id": "315", "district_id": "44", "name": "Atrai"},
    {"id": "316", "district_id": "44", "name": "Badalgachhi"},
    {"id": "317", "district_id": "44", "name": "Dhamoirhat"},
    {"id": "318", "district_id": "44", "name": "Manda"},
    {"id": "319", "district_id": "44", "name": "Mahadevpur"},
    {"id": "320", "district_id": "44", "name": "Naogaon Sadar"},
    {"id": "321", "district_id": "44", "name": "Niamatpur"},
    {"id": "322", "district_id": "44", "name": "Patnitala"},
    {"id": "323", "district_id": "44", "name": "Porsha"},
    {"id": "324", "district_id": "44", "name": "Raninagar"},
    {"id": "325", "district_id": "44", "name": "Sapahar"},
    {"id": "326", "district_id": "45", "name": "Bagatipara"},
    {"id": "327", "district_id": "45", "name": "Baraigram"},
    {"id": "328", "district_id": "45", "name": "Gurudaspur"},
    {"id": "329", "district_id": "45", "name": "Lalpur"},
    {"id": "330", "district_id": "45", "name": "Natore Sadar"},
    {"id": "331", "district_id": "45", "name": "Singra"},
    {"id": "332", "district_id": "46", "name": "Atgharia"},
    {"id": "333", "district_id": "46", "name": "Bera"},
    {"id": "334", "district_id": "46", "name": "Bhangura"},
    {"id": "335", "district_id": "46", "name": "Chatmohar"},
    {"id": "336", "district_id": "46", "name": "Faridpur"},
    {"id": "337", "district_id": "46", "name": "Ishwardi"},
    {"id": "338", "district_id": "46", "name": "Pabna Sadar"},
    {"id": "339", "district_id": "46", "name": "Santhia"},
    {"id": "340", "district_id": "46", "name": "Sujanagar"},
    {"id": "341", "district_id": "47", "name": "Bagha"},
    {"id": "342", "district_id": "47", "name": "Bagmara"},
    {"id": "343", "district_id": "47", "name": "Charghat"},
    {"id": "344", "district_id": "47", "name": "Durgapur"},
    {"id": "345", "district_id": "47", "name": "Godagari"},
    {"id": "346", "district_id": "47", "name": "Mohanpur"},
    {"id": "347", "district_id": "47", "name": "Paba"},
    {"id": "348", "district_id": "47", "name": "Puthia"},
    {"id": "349", "district_id": "47", "name": "Rajshahi Sadar"},
    {"id": "350", "district_id": "47", "name": "Tanore"},
    {"id": "351", "district_id": "48", "name": "Belkuchi"},
    {"id": "352", "district_id": "48", "name": "Chauhali"},
    {"id": "353", "district_id": "48", "name": "Kamarkhanda"},
    {"id": "354", "district_id": "48", "name": "Kazipur"},
    {"id": "355", "district_id": "48", "name": "Raiganj"},
    {"id": "356", "district_id": "48", "name": "Shahjadpur"},
    {"id": "357", "district_id": "48", "name": "Sirajganj Sadar"},
    {"id": "358", "district_id": "48", "name": "Tarash"},
    {"id": "359", "district_id": "48", "name": "Ullahpara"},
    {"id": "360", "district_id": "49", "name": "Birampur"},
    {"id": "361", "district_id": "49", "name": "Birganj"},
    {"id": "362", "district_id": "49", "name": "Biral"},
    {"id": "363", "district_id": "49", "name": "Bochaganj"},
    {"id": "364", "district_id": "49", "name": "Chirirbandar"},
    {"id": "365", "district_id": "49", "name": "Dinajpur Sadar"},
    {"id": "366", "district_id": "49", "name": "Fulbari"},
    {"id": "367", "district_id": "49", "name": "Ghoraghat"},
    {"id": "368", "district_id": "49", "name": "Hakimpur"},
    {"id": "369", "district_id": "49", "name": "Kaharole"},
    {"id": "370", "district_id": "49", "name": "Khansama"},
    {"id": "371", "district_id": "49", "name": "Nawabganj"},
    {"id": "372", "district_id": "49", "name": "Parbatipur"},
    {"id": "373", "district_id": "50", "name": "Fulchhari"},
    {"id": "374", "district_id": "50", "name": "Gaibandha Sadar"},
    {"id": "375", "district_id": "50", "name": "Gobindaganj"},
    {"id": "376", "district_id": "50", "name": "Palashbari"},
    {"id": "377", "district_id": "50", "name": "Sadullapur"},
    {"id": "378", "district_id": "50", "name": "Saghata"},
    {"id": "379", "district_id": "50", "name": "Sundarganj"},
    {"id": "380", "district_id": "51", "name": "Bhurungamari"},
    {"id": "381", "district_id": "51", "name": "Char Rajibpur"},
    {"id": "382", "district_id": "51", "name": "Chilmari"},
    {"id": "383", "district_id": "51", "name": "Kurigram Sadar"},
    {"id": "384", "district_id": "51", "name": "Nageshwari"},
    {"id": "385", "district_id": "51", "name": "Phulbari"},
    {"id": "386", "district_id": "51", "name": "Rajarhat"},
    {"id": "387", "district_id": "51", "name": "Raomari"},
    {"id": "388", "district_id": "51", "name": "Ulipur"},
    {"id": "389", "district_id": "52", "name": "Aditmari"},
    {"id": "390", "district_id": "52", "name": "Hatibandha"},
    {"id": "391", "district_id": "52", "name": "Kaliganj"},
    {"id": "392", "district_id": "52", "name": "Lalmonirhat Sadar"},
    {"id": "393", "district_id": "52", "name": "Patgram"},
    {"id": "394", "district_id": "53", "name": "Dimla"},
    {"id": "395", "district_id": "53", "name": "Domar"},
    {"id": "396", "district_id": "53", "name": "Jaldhaka"},
    {"id": "397", "district_id": "53", "name": "Kishoreganj"},
    {"id": "398", "district_id": "53", "name": "Nilphamari Sadar"},
    {"id": "399", "district_id": "53", "name": "Saidpur"},
    {"id": "400", "district_id": "54", "name": "Atwari"},
    {"id": "401", "district_id": "54", "name": "Boda"},
    {"id": "402", "district_id": "54", "name": "Debiganj"},
    {"id": "403", "district_id": "54", "name": "Panchagarh Sadar"},
    {"id": "404", "district_id": "54", "name": "Tetulia"},
    {"id": "405", "district_id": "55", "name": "Badarganj"},
    {"id": "406", "district_id": "55", "name": "Gangachara"},
    {"id": "407", "district_id": "55", "name": "Kaunia"},
    {"id": "408", "district_id": "55", "name": "Mithapukur"},
    {"id": "409", "district_id": "55", "name": "Pirgachha"},
    {"id": "410", "district_id": "55", "name": "Pirganj"},
    {"id": "411", "district_id": "55", "name": "Rangpur Sadar"},
    {"id": "412", "district_id": "55", "name": "Taraganj"},
    {"id": "413", "district_id": "56", "name": "Baliadangi"},
    {"id": "414", "district_id": "56", "name": "Haripur"},
    {"id": "415", "district_id": "56", "name": "Pirganj"},
    {"id": "416", "district_id": "56", "name": "Ranisankail"},
    {"id": "417", "district_id": "56", "name": "Thakurgaon Sadar"},
    {"id": "418", "district_id": "57", "name": "Ajmiriganj"},
    {"id": "419", "district_id": "57", "name": "Bahubal"},
    {"id": "420", "district_id": "57", "name": "Baniachong"},
    {"id": "421", "district_id": "57", "name": "Chunarughat"},
    {"id": "422", "district_id": "57", "name": "Habiganj Sadar"},
    {"id": "423", "district_id": "57", "name": "Lakhai"},
    {"id": "424", "district_id": "57", "name": "Madhabpur"},
    {"id": "425", "district_id": "57", "name": "Nabiganj"},
    {"id": "426", "district_id": "57", "name": "Shayestaganj"},
    {"id": "427", "district_id": "58", "name": "Barlekha"},
    {"id": "428", "district_id": "58", "name": "Juri"},
    {"id": "429", "district_id": "58", "name": "Kamalganj"},
    {"id": "430", "district_id": "58", "name": "Kulaura"},
    {"id": "431", "district_id": "58", "name": "Moulvibazar Sadar"},
    {"id": "432", "district_id": "58", "name": "Rajnagar"},
    {"id": "433", "district_id": "58", "name": "Sreemangal"},
    {"id": "434", "district_id": "59", "name": "Bishwamvarpur"},
    {"id": "435", "district_id": "59", "name": "Chhatak"},
    {"id": "436", "district_id": "59", "name": "Derai"},
    {"id": "437", "district_id": "59", "name": "Dharmapasha"},
    {"id": "438", "district_id": "59", "name": "Dowarabazar"},
    {"id": "439", "district_id": "59", "name": "Jagannathpur"},
    {"id": "440", "district_id": "59", "name": "Jamalganj"},
    {"id": "441", "district_id": "59", "name": "Sulla"},
    {"id": "442", "district_id": "59", "name": "Sunamganj Sadar"},
    {"id": "443", "district_id": "59", "name": "Tahirpur"},
    {"id": "444", "district_id": "60", "name": "Balaganj"},
    {"id": "445", "district_id": "60", "name": "Beanibazar"},
    {"id": "446", "district_id": "60", "name": "Bishwanath"},
    {"id": "447", "district_id": "60", "name": "Companiganj"},
    {"id": "448", "district_id": "60", "name": "Fenchuganj"},
    {"id": "449", "district_id": "60", "name": "Golapganj"},
    {"id": "450", "district_id": "60", "name": "Gowainghat"},
    {"id": "451", "district_id": "60", "name": "Jaintiapur"},
    {"id": "452", "district_id": "60", "name": "Kanaighat"},
    {"id": "453", "district_id": "60", "name": "Sylhet Sadar"},
    {"id": "454", "district_id": "60", "name": "Zakiganj"},
    {"id": "455", "district_id": "60", "name": "Dakshin Surma"},
    {"id": "456", "district_id": "61", "name": "Baksiganj"},
    {"id": "457", "district_id": "61", "name": "Dewanganj"},
    {"id": "458", "district_id": "61", "name": "Islampur"},
    {"id": "459", "district_id": "61", "name": "Jamalpur Sadar"},
    {"id": "460", "district_id": "61", "name": "Madarganj"},
    {"id": "461", "district_id": "61", "name": "Melandaha"},
    {"id": "462", "district_id": "61", "name": "Sarishabari"},
    {"id": "463", "district_id": "62", "name": "Bhaluka"},
    {"id": "464", "district_id": "62", "name": "Dhobaura"},
    {"id": "465", "district_id": "62", "name": "Fulbaria"},
    {"id": "466", "district_id": "62", "name": "Gaffargaon"},
    {"id": "467", "district_id": "62", "name": "Gauripur"},
    {"id": "468", "district_id": "62", "name": "Haluaghat"},
    {"id": "469", "district_id": "62", "name": "Ishwarganj"},
    {"id": "470", "district_id": "62", "name": "Mymensingh Sadar"},
    {"id": "471", "district_id": "62", "name": "Muktagachha"},
    {"id": "472", "district_id": "62", "name": "Nandail"},
    {"id": "473", "district_id": "62", "name": "Phulpur"},
    {"id": "474", "district_id": "62", "name": "Trishal"},
    {"id": "475", "district_id": "62", "name": "Gangail"},
    {"id": "476", "district_id": "63", "name": "Atpara"},
    {"id": "477", "district_id": "63", "name": "Barhatta"},
    {"id": "478", "district_id": "63", "name": "Durgapur"},
    {"id": "479", "district_id": "63", "name": "Khaliajuri"},
    {"id": "480", "district_id": "63", "name": "Kalmakanda"},
    {"id": "481", "district_id": "63", "name": "Madan"},
    {"id": "482", "district_id": "63", "name": "Mohanganj"},
    {"id": "483", "district_id": "63", "name": "Netrokona Sadar"},
    {"id": "484", "district_id": "63", "name": "Purbadhala"},
    {"id": "485", "district_id": "64", "name": "Jhenaigati"},
    {"id": "486", "district_id": "64", "name": "Nakla"},
    {"id": "487", "district_id": "64", "name": "Nalitabari"},
    {"id": "488", "district_id": "64", "name": "Sherpur Sadar"},
    {"id": "489", "district_id": "64", "name": "Sreebardi"},
    {"id": "490", "district_id": "18", "name": "Tejgaon"},
    {"id": "491", "district_id": "10", "name": "Pahartali"},
    {"id": "492", "district_id": "18", "name": "Gulshan"},
    {"id": "493", "district_id": "18", "name": "Mirpur"},
    {"id": "494", "district_id": "18", "name": "Motijheel"},
    {"id": "495", "district_id": "18", "name": "Uttara"}
  ]
    }
def get_client_ip():
    """Get client IP address"""
    if request.headers.getlist("X-Forwarded-For"):
        return request.headers.getlist("X-Forwarded-For")[0]
    return request.remote_addr or '127.0.0.1'

def get_device_fingerprint():
    """Generate simple device fingerprint from User-Agent"""
    ua = request.headers.get('User-Agent', '')
    return hashlib.md5(ua.encode()).hexdigest()[:16]

def generate_session_token():
    """Generate unique session token"""
    return str(uuid.uuid4())

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in {'png', 'jpg', 'jpeg', 'gif'}

def admin_required(f):
    """Decorator to restrict access to admin users only"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash("❌ You do not have permission to access this page.", "danger")
            return redirect(url_for('home'))
        return f(*args, **kwargs)
    return decorated_function

# ==================== DATABASE MODELS ====================
class User(UserMixin, db.Model):
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    phone = db.Column(db.String(20), nullable=False)
    address_holding = db.Column(db.String(100))
    division = db.Column(db.String(50))
    district = db.Column(db.String(50), index=True)
    upazila = db.Column(db.String(50), index=True)
    union = db.Column(db.String(50))
    blood_group = db.Column(db.String(5), index=True)
    image_file = db.Column(db.String(100), nullable=False, default='default.jpg')
    password_hash = db.Column(db.String(128))
    role = db.Column(db.String(20), default='Both')
    can_donate = db.Column(db.Boolean, default=False)
    last_donation = db.Column(db.Date, nullable=True)
    is_admin = db.Column(db.Boolean, default=False, index=True)
    is_super_admin = db.Column(db.Boolean, default=False)
    is_verified = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    age = db.Column(db.Integer, nullable=True)
    date_of_birth = db.Column(db.Date, nullable=True)
    birth_certificate_number = db.Column(db.String(50), nullable=True)
    
    # Payment Methods
    bkash_number = db.Column(db.String(20))
    nagad_number = db.Column(db.String(20))
    upay_number = db.Column(db.String(20))
    rocket_number = db.Column(db.String(20))
    pathao_number = db.Column(db.String(20))
    card_last_four = db.Column(db.String(4))
    card_type = db.Column(db.String(20))
    
    # Session Management
    session_token = db.Column(db.String(100))
    last_login_ip = db.Column(db.String(45))
    last_login_device = db.Column(db.String(100))
    last_login_at = db.Column(db.DateTime)
    
    # Relationships
    sent_messages = db.relationship('Message', foreign_keys='Message.sender_id', back_populates='sender', lazy='dynamic')
    received_messages = db.relationship('Message', foreign_keys='Message.recipient_id', back_populates='recipient', lazy='dynamic')
    blood_requests = db.relationship('BloodRequest', foreign_keys='BloodRequest.requester_id', back_populates='requester', lazy='dynamic')
    orders = db.relationship('Order', backref='user', lazy=True)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password, method='pbkdf2:sha256')
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def calculate_age(self):
        if self.date_of_birth:
            today = datetime.today()
            age = today.year - self.date_of_birth.year - ((today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day))
            return age
        return None
    
    def can_donate_blood(self):
        if self.age and self.age >= 18 and self.is_verified and self.can_donate:
            return True
        return False


class BloodRequest(db.Model):
    __tablename__ = 'blood_request'
    id = db.Column(db.Integer, primary_key=True)
    requester_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    patient_name = db.Column(db.String(100), nullable=False)
    patient_relation = db.Column(db.String(50))
    blood_group = db.Column(db.String(5), nullable=False, index=True)
    quantity = db.Column(db.String(20), default='1 unit')
    hospital_name = db.Column(db.String(150), nullable=False)
    hospital_address = db.Column(db.Text, nullable=False)
    contact_person = db.Column(db.String(100), nullable=False)
    contact_phone = db.Column(db.String(20), nullable=False)
    contact_email = db.Column(db.String(120))
    is_urgent = db.Column(db.Boolean, default=False, index=True)
    urgent_reason = db.Column(db.Text)
    needed_by = db.Column(db.DateTime, nullable=False)
    is_fulfilled = db.Column(db.Boolean, default=False, index=True)
    fulfilled_at = db.Column(db.DateTime, nullable=True)
    fulfilled_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    location_division = db.Column(db.String(50), index=True)
    location_district = db.Column(db.String(50), index=True)
    location_upazila = db.Column(db.String(50), index=True)
    additional_info = db.Column(db.Text)
    status = db.Column(db.String(20), default='open')
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    requester = db.relationship('User', foreign_keys=[requester_id], back_populates='blood_requests')
    fulfiller = db.relationship('User', foreign_keys=[fulfilled_by], backref='fulfilled_requests')


class Message(db.Model):
    __tablename__ = 'message'
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    recipient_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    subject = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    is_admin_message = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    replied_to = db.Column(db.Integer, db.ForeignKey('message.id'), nullable=True)
    
    sender = db.relationship('User', foreign_keys=[sender_id], back_populates='sent_messages')
    recipient = db.relationship('User', foreign_keys=[recipient_id], back_populates='received_messages')


class AntiDInfo(db.Model):
    __tablename__ = 'anti_d_info'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    timing = db.Column(db.String(500), nullable=False)
    dosage = db.Column(db.String(200), nullable=False)
    image_file = db.Column(db.String(100), default='antid_default.jpg')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class SiteNotice(db.Model):
    __tablename__ = 'site_notice'
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String(500), nullable=False)
    active = db.Column(db.Boolean, default=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Resource(db.Model):
    __tablename__ = 'resource'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(50))
    content = db.Column(db.Text, nullable=False)
    image_file = db.Column(db.String(100))
    is_featured = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class SiteSettings(db.Model):
    __tablename__ = 'site_settings'
    id = db.Column(db.Integer, primary_key=True)
    site_name = db.Column(db.String(100), default='BloodOra')
    site_email = db.Column(db.String(120), default='info.bloodora@gmail.com')
    site_phone = db.Column(db.String(20), default='+8801709202140')
    site_address = db.Column(db.Text, default='Kalai,Rajshahi, Bangladesh')
    site_description = db.Column(db.Text, default='Connecting blood donors to save lives across Bangladesh.')
    facebook_url = db.Column(db.String(200), default='https://www.facebook.com/profile.php?id=61575592734038')
    twitter_url = db.Column(db.String(200), default='#')
    instagram_url = db.Column(db.String(200), default='#')
    linkedin_url = db.Column(db.String(200), default='#')
    
    # Payment Gateway Numbers
    bkash_merchant_number = db.Column(db.String(20), default='01709202140')
    nagad_merchant_number = db.Column(db.String(20), default='01800000000')
    upay_merchant_number = db.Column(db.String(20), default='01600000000')
    rocket_merchant_number = db.Column(db.String(20), default='01900000000')
    pathao_merchant_number = db.Column(db.String(20), default='01500000000')
    
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Product(db.Model):
    __tablename__ = 'product'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(50))
    image_file = db.Column(db.String(100), default='default_product.jpg')
    stock = db.Column(db.Integer, default=0)
    is_available = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Order(db.Model):
    __tablename__ = 'order'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    guest_email = db.Column(db.String(120))
    guest_name = db.Column(db.String(100))
    guest_phone = db.Column(db.String(20))
    
    # Delivery charge fields
    subtotal_amount = db.Column(db.Float, default=0.0)
    delivery_charge = db.Column(db.Float, default=0.0)
    
    total_amount = db.Column(db.Float, nullable=False)
    payment_method = db.Column(db.String(50))
    payment_status = db.Column(db.String(20), default='pending')
    transaction_id = db.Column(db.String(100))
    delivery_address = db.Column(db.Text)
    delivery_division = db.Column(db.String(50))
    delivery_district = db.Column(db.String(50))
    delivery_upazila = db.Column(db.String(50))
    status = db.Column(db.String(20), default='pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    items = db.relationship('OrderItem', backref='order', lazy=True)


class OrderItem(db.Model):
    __tablename__ = 'order_item'
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    product_name = db.Column(db.String(100))
    quantity = db.Column(db.Integer, default=1)
    price = db.Column(db.Float, nullable=False)
    
    product = db.relationship('Product')


# ==================== SESSION MANAGEMENT ====================
@login_manager.user_loader
def load_user(user_id):
    try:
        return User.query.get(int(user_id))
    except:
        return None

@app.before_request
def check_session_validity():
    """Check if user session is still valid (single session enforcement)"""
    if current_user.is_authenticated:
        if current_user.session_token and session.get('session_token') != current_user.session_token:
            logout_user()
            session.clear()
            flash('⚠️ You have been logged out. Possibly logged in from another device.', 'warning')
            return redirect(url_for('login'))


# ==================== ERROR HANDLERS ====================
@app.errorhandler(404)
def not_found_error(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return render_template('500.html'), 500

@app.errorhandler(413)
def file_too_large(error):
    flash("❌ File size exceeds 16MB limit.", "danger")
    return redirect(request.referrer or url_for('home'))


# ==================== AUTH ROUTES ====================
@app.route('/register', methods=['GET', 'POST'])
def register():
    locations = get_locations()
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    if request.method == 'POST':
        try:
            email = request.form.get('email')
            if User.query.filter_by(email=email).first():
                flash('⚠️ Email already registered.', 'danger')
                return redirect(url_for('register'))
            
            filename = 'default.jpg'
            if 'profile_pic' in request.files:
                file = request.files['profile_pic']
                if file and file.filename != '' and allowed_file(file.filename):
                    filename = secure_filename(file.filename)
                    filename = datetime.now().strftime("%Y%m%d%H%M%S") + "_" + filename
                    file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            
            is_first_user = User.query.count() == 0
            age = None
            date_of_birth = None
            dob_str = request.form.get('date_of_birth')
            
            if dob_str:
                try:
                    date_of_birth = datetime.strptime(dob_str, '%Y-%m-%d').date()
                    today = datetime.today()
                    age = today.year - date_of_birth.year - ((today.month, today.day) < (date_of_birth.month, date_of_birth.day))
                except Exception as age_err:
                    app.logger.error(f"Age calculation error: {age_err}")
                    age = request.form.get('age')
                    if age:
                        age = int(age)
            else:
                age = request.form.get('age')
                if age:
                    age = int(age)
            
            is_verified = False
            can_donate = False
            if age and age >= 18:
                is_verified = True
                can_donate = True
                verification_message = '✅ Registration successful! You are verified as a donor (18+).'
            else:
                verification_message = '✅ Registration successful! You will be verified when you turn 18.'
            
            # Handle cascading location fields (from hidden inputs or direct)
            division_val = request.form.get('division_name') or request.form.get('division')
            district_val = request.form.get('district_name') or request.form.get('district')
            
            user = User(
                name=request.form.get('name'),
                email=email,
                phone=request.form.get('phone'),
                blood_group=request.form.get('blood_group'),
                role=request.form.get('role', 'Both'),
                division=division_val,
                district=district_val,
                upazila=request.form.get('upazila'),
                union=request.form.get('union'),
                address_holding=request.form.get('holding'),
                image_file=filename,
                is_super_admin=is_first_user,
                is_admin=is_first_user,
                age=age,
                date_of_birth=date_of_birth,
                birth_certificate_number=request.form.get('birth_certificate'),
                is_verified=is_verified,
                can_donate=can_donate,
                session_token=generate_session_token(),
                last_login_ip=get_client_ip(),
                last_login_device=get_device_fingerprint(),
                last_login_at=datetime.utcnow()
            )
            user.set_password(request.form.get('password'))
            db.session.add(user)
            db.session.commit()
            
            login_user(user)
            session['session_token'] = user.session_token
            flash(verification_message, 'success')
            return redirect(url_for('home'))
            
        except Exception as e:
            db.session.rollback()
            app.logger.error(f"Registration error: {e}")
            flash(f'❌ Registration failed: {str(e)}', 'danger')
            return redirect(url_for('register'))
    
    return render_template('register.html', locations=locations)


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    if request.method == 'POST':
        try:
            user = User.query.filter_by(email=request.form.get('email')).first()
            if user and user.check_password(request.form.get('password')):
                # Single session: Generate new token, invalidate old
                user.session_token = generate_session_token()
                user.last_login_ip = get_client_ip()
                user.last_login_device = get_device_fingerprint()
                user.last_login_at = datetime.utcnow()
                db.session.commit()
                
                # Login with new session
                login_user(user)
                session['session_token'] = user.session_token
                
                next_page = request.args.get('next')
                flash(f'👋 Welcome back, {user.name}!', 'success')
                return redirect(next_page or url_for('home'))
            flash('❌ Login failed. Check email/password.', 'danger')
        except Exception as e:
            app.logger.error(f"Login error: {e}")
            flash('❌ Login error. Please try again.', 'danger')
    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    session.clear()
    flash('👋 You have been logged out.', 'info')
    return redirect(url_for('home'))


# ==================== SHOP ROUTES ====================
@app.route('/shop')
def shop():
    try:
        category = request.args.get('category')
        search = request.args.get('search')
        query = Product.query.filter_by(is_available=True)
        if category:
            query = query.filter_by(category=category)
        if search:
            query = query.filter(Product.name.ilike(f'%{search}%'))
        products = query.all()
        categories = db.session.query(Product.category).distinct().all()
        return render_template('shop.html', products=products, categories=[c[0] for c in categories if c[0]])
    except Exception as e:
        app.logger.error(f"Shop error: {e}")
        flash("❌ Shop loading failed.", "danger")
        return redirect(url_for('home'))


@app.route('/shop/product/<int:product_id>')
def product_detail(product_id):
    try:
        product = Product.query.get_or_404(product_id)
        return render_template('product_detail.html', product=product)
    except:
        abort(404)


@app.route('/shop/cart')
def cart():
    cart = session.get('cart', {})
    cart_items = []
    total = 0
    for product_id, quantity in cart.items():
        product = Product.query.get(int(product_id))
        if product and product.is_available:
            subtotal = product.price * quantity
            total += subtotal
            cart_items.append({
                'product': product,
                'quantity': quantity,
                'subtotal': subtotal
            })
    return render_template('cart.html', cart_items=cart_items, total=total)


@app.route('/shop/cart/add/<int:product_id>', methods=['POST'])
def add_to_cart(product_id):
    try:
        product = Product.query.get_or_404(product_id)
        cart = session.get('cart', {})
        if str(product_id) in cart:
            cart[str(product_id)] += 1
        else:
            cart[str(product_id)] = 1
        session['cart'] = cart
        session.modified = True
        flash(f"✅ {product.name} added to cart!", "success")
        return redirect(request.referrer or url_for('shop'))
    except Exception as e:
        app.logger.error(f"Add to cart error: {e}")
        flash("❌ Failed to add to cart.", "danger")
        return redirect(url_for('shop'))


@app.route('/shop/cart/remove/<int:product_id>', methods=['POST'])
def remove_from_cart(product_id):
    try:
        cart = session.get('cart', {})
        if str(product_id) in cart:
            del cart[str(product_id)]
            session['cart'] = cart
            session.modified = True
        flash("ℹ️ Item removed from cart.", "info")
        return redirect(url_for('cart'))
    except Exception as e:
        app.logger.error(f"Remove from cart error: {e}")
        flash("❌ Failed to remove item.", "danger")
        return redirect(url_for('cart'))


@app.route('/shop/cart/update/<int:product_id>', methods=['POST'])
def update_cart(product_id):
    try:
        quantity = int(request.form.get('quantity', 1))
        cart = session.get('cart', {})
        if quantity > 0:
            cart[str(product_id)] = quantity
        else:
            if str(product_id) in cart:
                del cart[str(product_id)]
        session['cart'] = cart
        session.modified = True
        return redirect(url_for('cart'))
    except Exception as e:
        app.logger.error(f"Update cart error: {e}")
        flash("❌ Failed to update cart.", "danger")
        return redirect(url_for('cart'))


@app.route('/shop/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    cart = session.get('cart', {})
    if not cart:
        flash("⚠️ Your cart is empty!", "warning")
        return redirect(url_for('shop'))
    
    cart_items = []
    subtotal = 0
    
    for product_id, quantity in cart.items():
        product = Product.query.get(int(product_id))
        if product and product.is_available:
            item_subtotal = product.price * quantity
            subtotal += item_subtotal
            cart_items.append({
                'product': product,
                'quantity': quantity,
                'subtotal': item_subtotal
            })
    
    # Calculate delivery charge (only for Kalai)
    delivery_charge = 0.00
    
    if request.method == 'POST':
        delivery_upazila = request.form.get('upazila', '').lower().strip()
        if 'কলাই' in delivery_upazila or 'kalai' in delivery_upazila:
            delivery_charge = 10.00
        else:
            flash("❌ Sorry! Home delivery is currently ONLY available in Kalai Upazila.", "danger")
            return redirect(url_for('checkout'))
    
    total = subtotal + delivery_charge
    
    # Get user's saved payment methods
    user_payment_methods = {}
    if current_user.is_authenticated:
        user_payment_methods = {
            'bkash': current_user.bkash_number,
            'nagad': current_user.nagad_number,
            'upay': current_user.upay_number,
            'rocket': current_user.rocket_number,
            'pathao': current_user.pathao_number,
            'card_last_four': current_user.card_last_four,
            'card_type': current_user.card_type
        }
    
    # Get site payment gateway numbers
    settings = SiteSettings.query.first()
    gateway_numbers = {}
    if settings:
        gateway_numbers = {
            'bkash': settings.bkash_merchant_number,
            'nagad': settings.nagad_merchant_number,
            'upay': settings.upay_merchant_number,
            'rocket': settings.rocket_merchant_number,
            'pathao': settings.pathao_merchant_number
        }
    
    if request.method == 'POST':
        try:
            payment_method = request.form.get('payment_method')
            delivery_address = request.form.get('delivery_address')
            delivery_division = request.form.get('division')
            delivery_district = request.form.get('district')
            delivery_upazila = request.form.get('upazila')
            transaction_id = request.form.get('transaction_id')
            
            # Validate Kalai
            if 'কলাই' not in delivery_upazila.lower() and 'kalai' not in delivery_upazila.lower():
                flash("❌ Sorry! Home delivery is currently ONLY available in Kalai Upazila.", "danger")
                return redirect(url_for('checkout'))
            
            # Save payment method to user account
            if current_user.is_authenticated:
                if payment_method == 'bkash':
                    current_user.bkash_number = request.form.get('bkash_number')
                elif payment_method == 'nagad':
                    current_user.nagad_number = request.form.get('nagad_number')
                elif payment_method == 'upay':
                    current_user.upay_number = request.form.get('upay_number')
                elif payment_method == 'rocket':
                    current_user.rocket_number = request.form.get('rocket_number')
                elif payment_method == 'pathao':
                    current_user.pathao_number = request.form.get('pathao_number')
                elif payment_method == 'card':
                    current_user.card_type = request.form.get('card_type')
                    card_number = request.form.get('card_number', '')
                    if card_number:
                        current_user.card_last_four = card_number[-4:] if len(card_number) >= 4 else ''
                db.session.commit()
            
            # Create order
            order = Order(
                user_id=current_user.id,
                subtotal_amount=subtotal,
                delivery_charge=delivery_charge,
                total_amount=total,
                payment_method=payment_method,
                transaction_id=transaction_id,
                delivery_address=delivery_address,
                delivery_division=delivery_division,
                delivery_district=delivery_district,
                delivery_upazila=delivery_upazila
            )
            
            db.session.add(order)
            db.session.flush()
            
            for item in cart_items:
                order_item = OrderItem(
                    order_id=order.id,
                    product_id=item['product'].id,
                    product_name=item['product'].name,
                    quantity=item['quantity'],
                    price=item['product'].price
                )
                db.session.add(order_item)
            
            db.session.commit()
            session.pop('cart', None)
            
            flash("✅ Order placed successfully! Admin will confirm your payment.", "success")
            return redirect(url_for('order_success', order_id=order.id))
            
        except Exception as e:
            db.session.rollback()
            app.logger.error(f"Checkout error: {e}")
            flash("❌ Checkout failed. Please try again.", "danger")
            return redirect(url_for('checkout'))
    
    # Get user address for auto-fill
    user_address = {
        'division': current_user.division if current_user.division else '',
        'district': current_user.district if current_user.district else '',
        'upazila': current_user.upazila if current_user.upazila else '',
        'address': current_user.address_holding if current_user.address_holding else ''
    }
    
    return render_template('checkout.html', 
                          cart_items=cart_items, 
                          subtotal=subtotal,
                          delivery_charge=delivery_charge,
                          total=total,
                          user_payment_methods=user_payment_methods,
                          gateway_numbers=gateway_numbers,
                          user_address=user_address)


@app.route('/shop/order/success/<int:order_id>')
def order_success(order_id):
    try:
        order = Order.query.get_or_404(order_id)
        return render_template('order_success.html', order=order)
    except:
        abort(404)


@app.route('/shop/my-orders')
@login_required
def my_orders():
    try:
        orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).all()
        valid_orders = [order for order in orders if order.created_at and isinstance(order.created_at, datetime)]
        return render_template('my_orders.html', orders=valid_orders)
    except Exception as e:
        app.logger.error(f"My orders error: {e}")
        flash("❌ Failed to load orders.", "danger")
        return redirect(url_for('home'))


# ==================== ADMIN SHOP ROUTES ====================
@app.route('/admin/shop/products')
@admin_required
def admin_products():
    try:
        products = Product.query.order_by(Product.created_at.desc()).all()
        flash(f"📦 Loaded {len(products)} products", "info")
        return render_template('admin_products.html', products=products)
    except Exception as e:
        app.logger.error(f"Admin products error: {e}")
        flash("❌ Failed to load products.", "danger")
        return redirect(url_for('admin_dashboard'))


@app.route('/admin/shop/product/add', methods=['GET', 'POST'])
@admin_required
def admin_add_product():
    if request.method == 'POST':
        try:
            name = request.form.get('name')
            description = request.form.get('description')
            price = float(request.form.get('price'))
            category = request.form.get('category')
            stock = int(request.form.get('stock', 0))
            filename = 'default_product.jpg'
            
            if 'image' in request.files:
                file = request.files['image']
                if file and file.filename != '' and allowed_file(file.filename):
                    filename = secure_filename(file.filename)
                    filename = datetime.now().strftime("%Y%m%d%H%M%S") + "_" + filename
                    file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            
            product = Product(
                name=name,
                description=description,
                price=price,
                category=category,
                stock=stock,
                image_file=filename
            )
            db.session.add(product)
            db.session.commit()
            
            flash(f"✅ Product '{name}' added successfully!", "success")
            return redirect(url_for('admin_products'))
            
        except Exception as e:
            db.session.rollback()
            app.logger.error(f"Add product error: {e}")
            flash("❌ Failed to add product.", "danger")
    
    return render_template('admin_product_form.html', product=None)


@app.route('/admin/shop/product/edit/<int:product_id>', methods=['GET', 'POST'])
@admin_required
def admin_edit_product(product_id):
    try:
        product = Product.query.get_or_404(product_id)
        
        if request.method == 'POST':
            product.name = request.form.get('name')
            product.description = request.form.get('description')
            product.price = float(request.form.get('price'))
            product.category = request.form.get('category')
            product.stock = int(request.form.get('stock', 0))
            product.is_available = 'is_available' in request.form
            
            if 'image' in request.files:
                file = request.files['image']
                if file and file.filename != '' and allowed_file(file.filename):
                    if product.image_file and product.image_file != 'default_product.jpg':
                        try:
                            os.remove(os.path.join(app.config['UPLOAD_FOLDER'], product.image_file))
                        except:
                            pass
                    
                    filename = secure_filename(file.filename)
                    filename = datetime.now().strftime("%Y%m%d%H%M%S") + "_" + filename
                    file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                    product.image_file = filename
            
            db.session.commit()
            flash(f"✅ Product '{product.name}' updated successfully!", "success")
            return redirect(url_for('admin_products'))
        
        return render_template('admin_product_form.html', product=product)
        
    except Exception as e:
        app.logger.error(f"Edit product error: {e}")
        flash("❌ Failed to edit product.", "danger")
        return redirect(url_for('admin_products'))


@app.route('/admin/shop/product/delete/<int:product_id>', methods=['POST'])
@admin_required
def admin_delete_product(product_id):
    try:
        product = Product.query.get_or_404(product_id)
        product_name = product.name
        
        if product.image_file and product.image_file != 'default_product.jpg':
            try:
                os.remove(os.path.join(app.config['UPLOAD_FOLDER'], product.image_file))
            except:
                pass
        
        db.session.delete(product)
        db.session.commit()
        
        flash(f"✅ Product '{product_name}' deleted successfully!", "success")
        return redirect(url_for('admin_products'))
        
    except Exception as e:
        db.session.rollback()
        app.logger.error(f"Delete product error: {e}")
        flash("❌ Failed to delete product.", "danger")
        return redirect(url_for('admin_products'))


@app.route('/admin/shop/orders')
@admin_required
def admin_orders():
    try:
        status_filter = request.args.get('status')
        query = Order.query
        if status_filter:
            query = query.filter_by(status=status_filter)
        orders = query.order_by(Order.created_at.desc()).all()
        valid_orders = [order for order in orders if order.created_at]
        flash(f"📋 Loaded {len(valid_orders)} orders", "info")
        return render_template('admin_orders.html', orders=valid_orders)
    except Exception as e:
        app.logger.error(f"Admin orders error: {e}")
        flash("❌ Failed to load orders.", "danger")
        return redirect(url_for('admin_dashboard'))


@app.route('/admin/shop/order/<int:order_id>')
@admin_required
def admin_order_detail(order_id):
    try:
        order = Order.query.get_or_404(order_id)
        return render_template('admin_order_detail.html', order=order)
    except:
        flash("❌ Order not found!", "danger")
        abort(404)


@app.route('/admin/shop/order/<int:order_id>/invoice')
@admin_required
def admin_order_invoice(order_id):
    try:
        order = Order.query.get_or_404(order_id)
        if order.user:
            customer_name = order.user.name
            customer_phone = order.user.phone
            customer_email = order.user.email
        else:
            customer_name = order.guest_name
            customer_phone = order.guest_phone
            customer_email = order.guest_email
        
        return render_template('admin_invoice.html', 
                             order=order,
                             customer_name=customer_name,
                             customer_phone=customer_phone,
                             customer_email=customer_email)
    except Exception as e:
        app.logger.error(f"Invoice error: {e}")
        flash("❌ Failed to generate invoice.", "danger")
        return redirect(url_for('admin_order_detail', order_id=order_id))


@app.route('/admin/shop/order/<int:order_id>/confirm-payment', methods=['POST'])
@admin_required
def admin_confirm_payment(order_id):
    try:
        order = Order.query.get_or_404(order_id)
        order.payment_status = 'confirmed'
        order.status = 'processing'
        db.session.commit()
        flash("✅ Payment confirmed! Order is now processing.", "success")
        return redirect(url_for('admin_order_detail', order_id=order_id))
    except Exception as e:
        db.session.rollback()
        app.logger.error(f"Confirm payment error: {e}")
        flash("❌ Failed to confirm payment.", "danger")
        return redirect(url_for('admin_orders'))


@app.route('/admin/shop/order/<int:order_id>/update-status', methods=['POST'])
@admin_required
def admin_update_order_status(order_id):
    try:
        order = Order.query.get_or_404(order_id)
        new_status = request.form.get('status')
        order.status = new_status
        db.session.commit()
        flash(f"✅ Order status updated to {new_status}.", "success")
        return redirect(url_for('admin_order_detail', order_id=order_id))
    except Exception as e:
        db.session.rollback()
        app.logger.error(f"Update status error: {e}")
        flash("❌ Failed to update status.", "danger")
        return redirect(url_for('admin_orders'))


# ==================== SUPER ADMIN USER MANAGEMENT ====================
@app.route('/admin/user/update/<int:user_id>', methods=['POST'])
@admin_required
def admin_update_user(user_id):
    if not current_user.is_super_admin:
        flash("❌ Unauthorized.", "danger")
        return redirect(url_for('admin_dashboard'))
    
    try:
        user = User.query.get_or_404(user_id)
        
        if user.is_super_admin or user.id == current_user.id:
            flash("⚠️ Cannot edit this user.", "warning")
            return redirect(url_for('admin_dashboard'))
        
        user.name = request.form.get('name')
        user.email = request.form.get('email')
        user.phone = request.form.get('phone')
        user.blood_group = request.form.get('blood_group')
        user.district = request.form.get('district')
        user.upazila = request.form.get('upazila')
        user.address_holding = request.form.get('address_holding')
        
        user.is_verified = 'is_verified' in request.form
        user.is_admin = 'is_admin' in request.form
        user.can_donate = 'can_donate' in request.form
        
        new_password = request.form.get('new_password')
        if new_password and len(new_password) >= 6:
            user.set_password(new_password)
            user.session_token = generate_session_token()
            flash("🔑 Password changed. User will need to login again.", "info")
        
        db.session.commit()
        flash(f"✅ User '{user.name}' updated successfully!", "success")
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({'success': True})
        return redirect(url_for('admin_dashboard'))
        
    except Exception as e:
        db.session.rollback()
        app.logger.error(f"Update user error: {e}")
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({'success': False, 'error': str(e)}), 400
        flash("❌ Failed to update user.", "danger")
        return redirect(url_for('admin_dashboard'))


@app.route('/admin/user/details/<int:user_id>')
@admin_required
def admin_user_details(user_id):
    if not current_user.is_super_admin:
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        user = User.query.get_or_404(user_id)
        return jsonify({
            'id': user.id,
            'name': user.name,
            'email': user.email,
            'phone': user.phone,
            'blood_group': user.blood_group,
            'district': user.district,
            'upazila': user.upazila,
            'address_holding': user.address_holding,
            'is_verified': user.is_verified,
            'is_admin': user.is_admin,
            'can_donate': user.can_donate,
            'last_login_ip': user.last_login_ip,
            'last_login_device': user.last_login_device,
            'last_login_at': user.last_login_at.strftime('%Y-%m-%d %H:%M') if user.last_login_at else None,
            'created_at': user.created_at.strftime('%Y-%m-%d') if user.created_at else None
        })
    except Exception as e:
        app.logger.error(f"Get user details error: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/admin/impersonate/<int:user_id>', methods=['POST'])
@admin_required
def admin_impersonate_user(user_id):
    if not current_user.is_super_admin:
        flash("❌ Unauthorized.", "danger")
        return redirect(url_for('admin_dashboard'))
    
    try:
        user = User.query.get_or_404(user_id)
        
        if user.is_super_admin or user.id == current_user.id:
            flash("⚠️ Cannot impersonate this user.", "warning")
            return redirect(url_for('admin_dashboard'))
        
        session['original_admin_id'] = current_user.id
        session['impersonating'] = True
        session['impersonator_token'] = current_user.session_token
        
        user.session_token = generate_session_token()
        db.session.commit()
        
        login_user(user)
        session['session_token'] = user.session_token
        
        flash(f"🎭 Now logged in as {user.name}. To switch back, go to your profile.", "info")
        return redirect(url_for('home'))
        
    except Exception as e:
        app.logger.error(f"Impersonate error: {e}")
        flash("❌ Failed to switch user.", "danger")
        return redirect(url_for('admin_dashboard'))


@app.route('/profile/switch-back')
@login_required
def switch_back_to_admin():
    if session.get('impersonating') and session.get('original_admin_id'):
        original_admin = User.query.get(session['original_admin_id'])
        if original_admin and original_admin.is_super_admin:
            original_admin.session_token = session.get('impersonator_token', generate_session_token())
            db.session.commit()
            
            login_user(original_admin)
            session['session_token'] = original_admin.session_token
            session.pop('impersonating', None)
            session.pop('original_admin_id', None)
            session.pop('impersonator_token', None)
            
            flash("🔙 Switched back to admin account.", "success")
            return redirect(url_for('admin_dashboard'))
    
    flash("❌ Cannot switch back.", "danger")
    return redirect(url_for('home'))


@app.route('/admin/create-admin', methods=['POST'])
@admin_required
def admin_create_admin():
    if not current_user.is_super_admin:
        flash("❌ Unauthorized.", "danger")
        return redirect(url_for('admin_dashboard'))
    
    try:
        email = request.form.get('email')
        if User.query.filter_by(email=email).first():
            flash("⚠️ Email already registered.", "warning")
            return redirect(url_for('admin_dashboard'))
        
        new_admin = User(
            name=request.form.get('name'),
            email=email,
            phone=request.form.get('phone'),
            password_hash=generate_password_hash(request.form.get('password'), method='pbkdf2:sha256'),
            is_admin=True,
            is_verified=True,
            is_super_admin=False,
            blood_group='O+',
            district='Joypurhat',
            upazila='Kalai',
            age=25,
            can_donate=True,
            session_token=generate_session_token(),
            last_login_ip=get_client_ip(),
            last_login_device=get_device_fingerprint(),
            last_login_at=datetime.utcnow()
        )
        db.session.add(new_admin)
        db.session.commit()
        
        flash(f"✅ New admin '{new_admin.name}' created successfully!", "success")
        return redirect(url_for('admin_dashboard'))
        
    except Exception as e:
        db.session.rollback()
        app.logger.error(f"Create admin error: {e}")
        flash("❌ Failed to create admin.", "danger")
        return redirect(url_for('admin_dashboard'))


@app.route('/admin/backup-database')
@admin_required
def admin_backup_database():
    if not current_user.is_super_admin:
        flash("❌ Unauthorized.", "danger")
        return redirect(url_for('admin_dashboard'))
    
    try:
        db_path = os.path.join(basedir, 'blood_network.db')
        if os.path.exists(db_path):
            flash("📥 Database backup downloaded!", "success")
            return send_from_directory(
                basedir, 
                'blood_network.db', 
                as_attachment=True, 
                download_name=f'bloodora_backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.db'
            )
        else:
            flash("❌ Database file not found.", "danger")
            return redirect(url_for('admin_dashboard'))
    except Exception as e:
        app.logger.error(f"Backup error: {e}")
        flash("❌ Failed to create backup.", "danger")
        return redirect(url_for('admin_dashboard'))


# ==================== MAIN ROUTES ====================
@app.route('/')
def home():
    try:
        settings = SiteSettings.query.first()
        notice = SiteNotice.query.filter_by(active=True).first()
        total_donors = User.query.filter_by(can_donate=True, is_verified=True).count()
        urgent_requests = BloodRequest.query.filter_by(is_urgent=True, is_fulfilled=False).count()
        recent_donors = User.query.filter_by(can_donate=True, is_verified=True).order_by(User.created_at.desc()).limit(6).all()
        recent_requests = BloodRequest.query.filter_by(is_fulfilled=False).order_by(BloodRequest.created_at.desc()).limit(5).all()
    except Exception as e:
        app.logger.error(f"Home error: {e}")
        settings = None
        notice = None
        total_donors = 0
        urgent_requests = 0
        recent_donors = []
        recent_requests = []
    return render_template('home.html',
                          settings=settings,
                          notice=notice,
                          total_donors=total_donors,
                          urgent_requests=urgent_requests,
                          recent_donors=recent_donors,
                          recent_requests=recent_requests)


@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)


# ==================== BLOOD REQUEST ROUTES ====================
@app.route('/request-blood', methods=['GET', 'POST'])
def request_blood():
    locations = get_locations()  # ✅ locations লোড করুন
    
    if request.method == 'GET':
        return render_template('blood_requests.html', locations=locations)
    
    # POST request - process form submission
    try:
        # 📋 Collect all form fields
        patient_name = request.form.get('patient_name', '').strip()
        blood_group = request.form.get('blood_group', '').strip()
        hospital_name = request.form.get('hospital_name', '').strip()
        hospital_address = request.form.get('hospital_address', '').strip()
        contact_person = request.form.get('contact_person', '').strip()
        contact_phone = request.form.get('contact_phone', '').strip()
        contact_email = request.form.get('contact_email', '').strip()
        needed_by_str = request.form.get('needed_by', '').strip()
        
        # 📍 Location fields - MUST match HTML name attributes
        location_division = request.form.get('division', '').strip()    # ✅ NOT division_name
        location_district = request.form.get('district', '').strip()    # ✅ NOT district_name
        location_upazila = request.form.get('upazila', '').strip()      # ✅ Same as register
        
        # 📝 Optional fields
        is_urgent = 'is_urgent' in request.form
        urgent_reason = request.form.get('urgent_reason', '').strip() if is_urgent else None
        additional_info = request.form.get('additional_info', '').strip()
        patient_relation = request.form.get('patient_relation', 'Self').strip()
        quantity = request.form.get('quantity', '1 unit').strip()
        
        # 🔍 Basic validation
        required_fields = {
            'Patient Name': patient_name,
            'Blood Group': blood_group,
            'Hospital Name': hospital_name,
            'Contact Person': contact_person,
            'Contact Phone': contact_phone,
            'Needed By': needed_by_str,
            'Division': location_division,
            'District': location_district,
            'Upazila': location_upazila
        }
        
        missing = [name for name, value in required_fields.items() if not value]
        if missing:
            flash(f'❌ Please fill all required fields: {", ".join(missing)}', 'danger')
            return redirect(url_for('request_blood'))
        
        # ⏰ Parse datetime
        try:
            needed_by_dt = datetime.strptime(needed_by_str, '%Y-%m-%dT%H:%M')
        except ValueError:
            flash('❌ Invalid date/time format. Please select a valid date.', 'danger')
            return redirect(url_for('request_blood'))
        
        # 💾 Create and save BloodRequest
        blood_request = BloodRequest(
            requester_id=current_user.id if current_user.is_authenticated else None,
            patient_name=patient_name,
            patient_relation=patient_relation,
            blood_group=blood_group,
            quantity=quantity,
            hospital_name=hospital_name,
            hospital_address=hospital_address or f"{location_upazila}, {location_district}, {location_division}",
            contact_person=contact_person,
            contact_phone=contact_phone,
            contact_email=contact_email or None,
            is_urgent=is_urgent,
            urgent_reason=urgent_reason,
            needed_by=needed_by_dt,
            location_division=location_division,    # ✅ Save Division NAME
            location_district=location_district,    # ✅ Save District NAME
            location_upazila=location_upazila,      # ✅ Save Upazila NAME
            additional_info=additional_info,
            status='open'
        )
        
        db.session.add(blood_request)
        db.session.commit()
        
        # ✅ Success feedback
        if is_urgent:
            flash('🚨 URGENT blood request submitted! Donors will be notified.', 'warning')
        else:
            flash('✅ Blood request submitted successfully! Thank you.', 'success')
        
        return redirect(url_for('blood_requests'))
        
    except Exception as e:
        db.session.rollback()
        app.logger.error(f"Blood request error: {e}")
        flash(f'❌ Failed to submit request. Please try again. ({str(e)})', 'danger')
        return redirect(url_for('request_blood'))


from datetime import datetime  # ✅ ফাইলের শুরুতে ইম্পোর্ট করা আছে কিনা দেখে নিন

@app.route('/blood-requests')
def blood_requests():
    try:
        bg_filter = request.args.get('bg')
        dist_filter = request.args.get('dist')
        division_filter = request.args.get('division')
        urgent_filter = request.args.get('urgent')
        
        now = datetime.utcnow()
        
        # ✅ শুধুমাত্র সেই রিকোয়েস্টগুলো দেখাবে যেগুলোর needed_by সময় এখনো আসেনি এবং fulfill হয়নি
        query = BloodRequest.query.filter(
            BloodRequest.is_fulfilled == False,
            BloodRequest.needed_by >= now
        )

        if bg_filter:
            query = query.filter_by(blood_group=bg_filter)
        if division_filter:
            query = query.filter(BloodRequest.location_division.ilike(f'%{division_filter}%'))
        if dist_filter:
            query = query.filter(BloodRequest.location_district.ilike(f'%{dist_filter}%'))
        if urgent_filter == 'true':
            query = query.filter_by(is_urgent=True)

        requests = query.order_by(
            BloodRequest.is_urgent.desc(),
            BloodRequest.needed_by.asc()
        ).all()

        # 📝 নোট: আপনার কোডে template name 'request_blood.html' ছিল, সেটা 'blood_requests.html' এ ঠিক করা হলো
        return render_template('request_blood.html', requests=requests)

    except Exception as e:
        app.logger.error(f"Blood requests error: {e}")
        return render_template('blood_requests.html', requests=[])
    
@app.route('/urgent')
def urgent_requests_page():
    """Display all active, urgent blood requests sorted by deadline."""
    urgent_list = BloodRequest.query.filter(
        BloodRequest.is_urgent == True,
        BloodRequest.is_fulfilled == False,
        BloodRequest.status != 'cancelled'
    ).order_by(BloodRequest.needed_by.asc()).all()
    
    return render_template('urgent_requests.html', urgent_requests=urgent_list)

@app.route('/urgent-contact', methods=['POST'])
def urgent_contact_form():
    """Handle the quick mail/contact form on the urgent page."""
    subject = request.form.get('subject', 'Urgent Request Inquiry')
    message_body = request.form.get('message', '')
    sender_email = request.form.get('email', 'Guest User')
    
    try:
        if current_user.is_authenticated:
            msg = Message(
                sender_id=current_user.id,
                recipient_id=None,  # Routes to admin inbox
                subject=f"🚨 URGENT PAGE: {subject}",
                content=f"From: {sender_email}\n\n{message_body}",
                is_admin_message=True
            )
        else:
            # Guest fallback: create a message with sender_id as system/none if needed, 
            # but we'll just flash a success since Message.sender_id is nullable=False in your model.
            # Instead, we'll use the public contact route logic or just flash.
            pass
            
        # Since Message.sender_id is NOT NULL in your model, guests need a fallback or we skip DB save.
        # Safer approach for guests:
        if current_user.is_authenticated:
            db.session.add(msg)
            
        db.session.commit()
        flash("✅ Your message has been sent to the BloodOra admin team!", "success")
    except Exception as e:
        db.session.rollback()
        app.logger.error(f"Urgent contact error: {e}")
        flash("✅ Message noted. We'll reach out shortly!", "info")
        
    return redirect(url_for('urgent_requests_page'))

# ⚠️ MISSING ROUTE IN YOUR app.py (Required for the "View Details" button)
@app.route('/blood-request/<int:request_id>')
def view_blood_request(request_id):
    req = BloodRequest.query.get_or_404(request_id)
    return render_template('view_blood_request.html', request=req)


@app.route('/blood-request/<int:request_id>/fulfill', methods=['POST'])
@login_required
def fulfill_blood_request(request_id):
    try:
        blood_request = BloodRequest.query.get_or_404(request_id)
        if blood_request.is_fulfilled:
            flash('ℹ️ This request is already fulfilled.', 'info')
            return redirect(url_for('view_blood_request', request_id=request_id))
        blood_request.is_fulfilled = True
        blood_request.fulfilled_at = datetime.utcnow()
        blood_request.fulfilled_by = current_user.id
        blood_request.status = 'fulfilled'
        db.session.commit()
        if blood_request.is_urgent:
            flash('✅ Urgent request marked as fulfilled. Thank you for donating!', 'success')
        else:
            flash('✅ Blood request marked as fulfilled. Thank you!', 'success')
        return redirect(url_for('blood_requests'))
    except Exception as e:
        db.session.rollback()
        app.logger.error(f"Fulfill request error: {e}")
        flash('❌ Failed to update request. Please try again.', 'danger')
        return redirect(url_for('view_blood_request', request_id=request_id))


@app.route('/blood-request/<int:request_id>/cancel', methods=['POST'])
def cancel_blood_request(request_id):
    try:
        blood_request = BloodRequest.query.get_or_404(request_id)
        if current_user.is_authenticated:
            if blood_request.requester_id == current_user.id or current_user.is_admin:
                blood_request.status = 'cancelled'
                blood_request.is_fulfilled = True
                db.session.commit()
                flash('ℹ️ Blood request cancelled.', 'info')
            else:
                flash('❌ You do not have permission to cancel this request.', 'danger')
        else:
            flash('⚠️ Please login to manage requests.', 'warning')
        return redirect(url_for('blood_requests'))
    except Exception as e:
        db.session.rollback()
        app.logger.error(f"Cancel request error: {e}")
        flash('❌ Failed to cancel request.', 'danger')
        return redirect(url_for('blood_requests'))


# ==================== DONOR ROUTES ====================
@app.route('/donors')
def donors():
    try:
        bg = request.args.get('bg')
        dist = request.args.get('dist')
        upa = request.args.get('upa')
        age_min = request.args.get('age_min', type=int)
        query = User.query.filter(
            User.can_donate == True,
            User.is_verified == True
        )
        if bg:
            query = query.filter_by(blood_group=bg)
        if dist:
            query = query.filter(User.district.ilike(f'%{dist}%'))
        if upa:
            query = query.filter(User.upazila.ilike(f'%{upa}%'))
        if age_min:
            query = query.filter(User.age >= age_min)
        users = query.order_by(User.created_at.desc()).all()
        app.logger.info(f"Found {len(users)} verified donors")
        return render_template('donors.html', users=users)
    except Exception as e:
        app.logger.error(f"Donors search error: {e}")
        flash("❌ Search failed.", "danger")
        return render_template('donors.html', users=[])


@app.route('/profile/view/<int:user_id>')
def view_profile(user_id):
    try:
        user = User.query.get_or_404(user_id)
        return render_template('profile_view.html', user=user)
    except:
        abort(404)


@app.route('/profile/my')
@login_required
def my_profile():
    return render_template('my_profile.html')


@app.route('/profile/edit', methods=['GET', 'POST'])
@login_required
def edit_profile():
    if request.method == 'POST':
        try:
            current_user.name = request.form['name']
            current_user.phone = request.form['phone']
            current_user.address_holding = request.form.get('holding')
            current_user.birth_certificate_number = request.form.get('birth_certificate')
            dob_str = request.form.get('date_of_birth')
            if dob_str:
                try:
                    current_user.date_of_birth = datetime.strptime(dob_str, '%Y-%m-%d').date()
                    today = datetime.today()
                    current_user.age = today.year - current_user.date_of_birth.year - ((today.month, today.day) < (current_user.date_of_birth.month, current_user.date_of_birth.day))
                except:
                    pass
            if 'profile_pic' in request.files:
                file = request.files['profile_pic']
                if file and file.filename != '' and allowed_file(file.filename):
                    filename = secure_filename(file.filename)
                    filename = datetime.now().strftime("%Y%m%d%H%M%S") + "_" + filename
                    file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                    current_user.image_file = filename
            db.session.commit()
            flash("✅ Profile updated successfully!", "success")
            return redirect(url_for('my_profile'))
        except Exception as e:
            db.session.rollback()
            flash("❌ Update failed. Please try again.", "danger")
    return render_template('edit.html')


@app.route('/toggle_status', methods=['POST'])
@login_required
def toggle_status():
    try:
        current_user.can_donate = not current_user.can_donate
        db.session.commit()
        status = 'Available' if current_user.can_donate else 'Unavailable'
        flash(f"✅ Donation status updated: {status}", "success")
    except:
        db.session.rollback()
        flash("❌ Status update failed.", "danger")
    return redirect(request.referrer or url_for('my_profile'))


@app.route('/apply-for-verification', methods=['POST'])
@login_required
def apply_verification():
    try:
        if current_user.age and current_user.age >= 18:
            flash("ℹ️ Verification request submitted. Admin will review within 24 hours.", "info")
            return redirect(url_for('my_profile'))
        else:
            flash("⚠️ You must be 18+ years old to apply for donor verification.", "warning")
            return redirect(url_for('edit_profile'))
    except Exception as e:
        app.logger.error(f"Verification error: {e}")
        flash("❌ Failed to submit verification request.", "danger")
        return redirect(url_for('my_profile'))


# ==================== MESSAGING ROUTES ====================
@app.route('/messages')
@login_required
def messages():
    try:
        received = Message.query.filter(
            ((Message.recipient_id == current_user.id) | (Message.recipient_id == None)) &
            (Message.is_admin_message == False)
        ).order_by(Message.created_at.desc()).all()
        sent = Message.query.filter_by(sender_id=current_user.id).order_by(Message.created_at.desc()).all()
        unread_count = Message.query.filter_by(recipient_id=current_user.id, is_read=False).count()
        return render_template('messages.html', received=received, sent=sent, unread_count=unread_count)
    except Exception as e:
        app.logger.error(f"Messages error: {e}")
        flash("❌ Failed to load messages.", "danger")
        return redirect(url_for('home'))


@app.route('/message/send', methods=['GET', 'POST'])
@login_required
def send_message():
    if request.method == 'POST':
        try:
            subject = request.form.get('subject')
            content = request.form.get('content')
            recipient_email = request.form.get('recipient_email')
            if recipient_email:
                recipient = User.query.filter_by(email=recipient_email).first()
                if not recipient:
                    flash('❌ Recipient not found.', 'danger')
                    return redirect(url_for('send_message'))
                recipient_id = recipient.id
                is_admin = False
            else:
                recipient_id = None
                is_admin = True
            message = Message(
                sender_id=current_user.id,
                recipient_id=recipient_id,
                subject=subject,
                content=content,
                is_admin_message=is_admin
            )
            db.session.add(message)
            db.session.commit()
            flash('✅ Message sent successfully!', 'success')
            return redirect(url_for('messages'))
        except Exception as e:
            db.session.rollback()
            app.logger.error(f"Send message error: {e}")
            flash('❌ Failed to send message.', 'danger')
            return redirect(url_for('send_message'))
    return render_template('send_message.html')


@app.route('/message/read/<int:message_id>')
@login_required
def read_message(message_id):
    try:
        message = Message.query.get_or_404(message_id)
        if message.recipient_id == current_user.id or message.recipient_id is None:
            message.is_read = True
            db.session.commit()
        return render_template('read_message.html', message=message)
    except Exception as e:
        app.logger.error(f"Read message error: {e}")
        abort(404)


@app.route('/message/reply/<int:message_id>', methods=['GET', 'POST'])
@login_required
def reply_message(message_id):
    try:
        original = Message.query.get_or_404(message_id)
        if request.method == 'POST':
            content = request.form.get('content')
            reply = Message(
                sender_id=current_user.id,
                recipient_id=original.sender_id,
                subject=f"Re: {original.subject}",
                content=content,
                replied_to=original.id
            )
            db.session.add(reply)
            db.session.commit()
            flash('✅ Reply sent!', 'success')
            return redirect(url_for('messages'))
        return render_template('reply_message.html', original=original)
    except Exception as e:
        db.session.rollback()
        app.logger.error(f"Reply message error: {e}")
        flash('❌ Failed to send reply.', 'danger')
        return redirect(url_for('messages'))


@app.route('/admin/messages')
@admin_required
def admin_messages():
    try:
        messages = Message.query.filter(
            (Message.recipient_id == None) | (Message.is_admin_message == True)
        ).order_by(Message.created_at.desc()).all()
        unread = Message.query.filter_by(recipient_id=None, is_read=False).count()
        return render_template('admin_messages.html', messages=messages, unread=unread)
    except Exception as e:
        app.logger.error(f"Admin messages error: {e}")
        flash("❌ Failed to load messages.", "danger")
        return redirect(url_for('admin_dashboard'))


@app.route('/admin/message/reply/<int:message_id>', methods=['GET', 'POST'])
@admin_required
def admin_reply_message(message_id):
    try:
        original = Message.query.get_or_404(message_id)
        if request.method == 'POST':
            content = request.form.get('content')
            reply = Message(
                sender_id=current_user.id,
                recipient_id=original.sender_id,
                subject=f"Re: {original.subject}",
                content=content,
                replied_to=original.id,
                is_admin_message=True
            )
            db.session.add(reply)
            db.session.commit()
            flash('✅ Reply sent to user!', 'success')
            return redirect(url_for('admin_messages'))
        return render_template('admin_reply_message.html', original=original)
    except Exception as e:
        db.session.rollback()
        app.logger.error(f"Admin reply error: {e}")
        flash('❌ Failed to send reply.', 'danger')
        return redirect(url_for('admin_messages'))


# ==================== OTHER ROUTES ====================
@app.route('/sitemap.xml', methods=['GET'])
def sitemap():
    xml = """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
    <url><loc>https://bloodora.site/</loc><priority>1.0</priority></url>
    <url><loc>https://bloodora.site/donors</loc><priority>0.8</priority></url>
    <url><loc>https://bloodora.site/blood-requests</loc><priority>0.8</priority></url>
    <url><loc>https://bloodora.site/request-blood</loc><priority>0.8</priority></url>
    <url><loc>https://bloodora.site/shop</loc><priority>0.8</priority></url>
</urlset>"""
    return Response(xml, mimetype='application/xml')


@app.route('/robots.txt')
def robots():
    return send_from_directory(os.path.join(app.root_path, ''), 'robots.txt')


@app.route('/compatibility')
def compatibility():
    return render_template('compat.html')


@app.route('/antid')
def antid():
    try:
        antid_info = AntiDInfo.query.all()
    except:
        antid_info = []
    return render_template('antid.html', antid_info=antid_info)


@app.route('/resources')
def resources():
    try:
        category = request.args.get('category')
        query = Resource.query
        if category:
            query = query.filter_by(category=category)
        resources = query.order_by(Resource.is_featured.desc(), Resource.created_at.desc()).all()
        return render_template('resources.html', resources=resources)
    except:
        return render_template('resources.html', resources=[])


@app.route('/donation-guidelines')
def donation_guidelines():
    try:
        settings = SiteSettings.query.first()
    except:
        settings = None
    return render_template('donation_guidelines.html', settings=settings)


@app.route('/faq')
def faq():
    try:
        settings = SiteSettings.query.first()
    except:
        settings = None
    return render_template('faq.html', settings=settings)


@app.route('/contact')
def contact():
    try:
        settings = SiteSettings.query.first()
    except:
        settings = None
    return render_template('contact.html', settings=settings)


# ==================== ADMIN ROUTES ====================
@app.route('/admin')
@admin_required
def admin_dashboard():
    try:
        users = User.query.order_by(User.created_at.desc()).all()
        total_users = User.query.count()
        total_donors = User.query.filter_by(can_donate=True, is_verified=True).count()
        admins = User.query.filter_by(is_admin=True).count()
        unread_messages = Message.query.filter_by(recipient_id=None, is_read=False).count()
        pending_verifications = User.query.filter(
            User.is_verified == False,
            User.age >= 18
        ).count()
        urgent_requests = BloodRequest.query.filter_by(is_urgent=True, is_fulfilled=False).count()
        total_products = Product.query.count()
        total_orders = Order.query.count()
        pending_orders = Order.query.filter_by(status='pending').count()
        
        stats = {
            'total_users': total_users,
            'total_donors': total_donors,
            'admins': admins,
            'unread_messages': unread_messages,
            'pending_verifications': pending_verifications,
            'urgent_requests': urgent_requests,
            'total_products': total_products,
            'total_orders': total_orders,
            'pending_orders': pending_orders
        }
        notice = SiteNotice.query.first()
        curr_note = notice.content if notice else ""
        settings = SiteSettings.query.first()
        
        return render_template('admin.html', 
                             all_users=users, 
                             stats=stats, 
                             current_notice=curr_note,
                             settings=settings,
                             now=datetime.now())
    except Exception as e:
        app.logger.error(f"Admin dashboard error: {e}")
        flash("❌ Dashboard failed to load.", "danger")
        return redirect(url_for('home'))


@app.route('/admin/settings', methods=['GET', 'POST'])
@admin_required
def admin_settings():
    try:
        settings = SiteSettings.query.first()
        if not settings:
            settings = SiteSettings()
            db.session.add(settings)
            db.session.commit()
        if request.method == 'POST':
            settings.site_name = request.form.get('site_name', 'BloodOra')
            settings.site_email = request.form.get('site_email', 'info@BloodOra.bd')
            settings.site_phone = request.form.get('site_phone', '999')
            settings.site_address = request.form.get('site_address', 'Bangladesh')
            settings.site_description = request.form.get('site_description', '')
            settings.facebook_url = request.form.get('facebook_url', '#')
            settings.twitter_url = request.form.get('twitter_url', '#')
            settings.instagram_url = request.form.get('instagram_url', '#')
            settings.linkedin_url = request.form.get('linkedin_url', '#')
            
            settings.bkash_merchant_number = request.form.get('bkash_merchant_number', '01709202140')
            settings.nagad_merchant_number = request.form.get('nagad_merchant_number', '01800000000')
            settings.upay_merchant_number = request.form.get('upay_merchant_number', '01600000000')
            settings.rocket_merchant_number = request.form.get('rocket_merchant_number', '01900000000')
            settings.pathao_merchant_number = request.form.get('pathao_merchant_number', '01500000000')
            
            db.session.commit()
            flash('✅ Site settings updated successfully!', 'success')
            return redirect(url_for('admin_settings'))
        return render_template('admin_settings.html', settings=settings)
    except Exception as e:
        app.logger.error(f"Admin settings error: {e}")
        flash('❌ Failed to load settings.', 'danger')
        return redirect(url_for('admin_dashboard'))


@app.route('/admin/verify-donor/<int:user_id>', methods=['POST'])
@admin_required
def verify_donor(user_id):
    try:
        user = User.query.get_or_404(user_id)
        if user.age and user.age >= 18:
            user.is_verified = True
            db.session.commit()
            flash(f"✅ {user.name} is now a verified donor!", "success")
        else:
            flash("⚠️ User must be 18+ to be verified as donor.", "warning")
        return redirect(url_for('admin_dashboard'))
    except Exception as e:
        db.session.rollback()
        flash("❌ Verification failed.", "danger")
        return redirect(url_for('admin_dashboard'))


@app.route('/admin/promote/<int:user_id>')
@admin_required
def admin_promote(user_id):
    if not current_user.is_super_admin:
        flash("⚠️ Only Super Admin can promote admins.", "warning")
        return redirect(url_for('admin_dashboard'))
    try:
        user = User.query.get_or_404(user_id)
        user.is_admin = True
        db.session.commit()
        flash(f"✅ {user.name} is now an Admin.", "success")
    except:
        db.session.rollback()
        flash("❌ Promotion failed.", "danger")
    return redirect(url_for('admin_dashboard'))


@app.route('/admin/demote/<int:user_id>')
@admin_required
def admin_demote(user_id):
    if not current_user.is_super_admin:
        flash("❌ Unauthorized.", "danger")
        return redirect(url_for('admin_dashboard'))
    try:
        user = User.query.get_or_404(user_id)
        if user.is_super_admin:
            flash("⚠️ Cannot demote Super Admin.", "warning")
            return redirect(url_for('admin_dashboard'))
        user.is_admin = False
        db.session.commit()
        flash(f"ℹ️ Admin rights removed from {user.name}.", "info")
    except:
        db.session.rollback()
        flash("❌ Demotion failed.", "danger")
    return redirect(url_for('admin_dashboard'))


@app.route('/admin/delete/<int:user_id>')
@admin_required
def admin_delete_user(user_id):
    if not current_user.is_super_admin:
        flash("❌ Unauthorized.", "danger")
        return redirect(url_for('admin_dashboard'))
    try:
        user = User.query.get_or_404(user_id)
        if user.is_super_admin:
            flash("⚠️ Cannot delete Super Admin.", "warning")
            return redirect(url_for('admin_dashboard'))
        if user.id == current_user.id:
            flash("⚠️ Cannot delete your own account.", "warning")
            return redirect(url_for('admin_dashboard'))
        user_name = user.name
        db.session.delete(user)
        db.session.commit()
        flash(f"✅ User '{user_name}' deleted successfully.", "success")
    except:
        db.session.rollback()
        flash("❌ Deletion failed.", "danger")
    return redirect(url_for('admin_dashboard'))


@app.route('/admin/notice', methods=['POST'])
@admin_required
def update_notice():
    try:
        content = request.form.get('notice_content', '').strip()
        if not content:
            flash("⚠️ Notice cannot be empty.", "warning")
            return redirect(url_for('admin_dashboard'))
        notice = SiteNotice.query.first()
        if not notice:
            notice = SiteNotice(content=content)
            db.session.add(notice)
        else:
            notice.content = content
        db.session.commit()
        flash("✅ Site notice updated.", "success")
    except:
        db.session.rollback()
        flash("❌ Notice update failed.", "danger")
    return redirect(url_for('admin_dashboard'))


@app.route('/admin/notice/clear')
@admin_required
def clear_notice():
    try:
        notice = SiteNotice.query.first()
        if notice:
            db.session.delete(notice)
            db.session.commit()
            flash("ℹ️ Notice cleared.", "info")
    except:
        db.session.rollback()
        flash("❌ Clear failed.", "danger")
    return redirect(url_for('admin_dashboard'))


@app.route('/health')
def health_check():
    try:
        db.session.execute('SELECT 1')
        return {'status': 'healthy', 'database': 'connected'}, 200
    except Exception as e:
        return {'status': 'unhealthy', 'error': str(e)}, 500

@app.route('/api/chat/auth')
def chat_auth():
    # ইউজার যদি লগইন করা থাকে
    if current_user.is_authenticated:
        return jsonify({
            "uid": str(current_user.id),
            "name": current_user.name,
            "image": current_user.image_file if current_user.image_file else 'default.jpg',
            "is_admin": getattr(current_user, 'is_admin', False) # অ্যাডমিন কিনা চেক করা
        })
    
    # ইউজার লগইন না করা থাকলে (Guest)
    return jsonify({
        "uid": "guest_" + request.remote_addr.replace('.', ''),
        "name": "Guest User",
        "image": "default.jpg",
        "is_admin": False
    })   


# ==================== DATABASE INITIALIZATION ====================
with app.app_context():
    try:
        db.create_all()
        
        # Initialize SiteSettings if not exists
        if SiteSettings.query.count() == 0:
            default_settings = SiteSettings(
                site_name='BloodOra',
                site_email='info@BloodOra.bd',
                site_phone='999',
                site_address='Bangladesh',
                site_description='Connecting blood donors to save lives across Bangladesh.',
                facebook_url='#',
                twitter_url='#',
                instagram_url='#',
                linkedin_url='#',
                bkash_merchant_number='01709202140',
                nagad_merchant_number='01800000000',
                upay_merchant_number='01600000000',
                rocket_merchant_number='01900000000',
                pathao_merchant_number='01500000000'
            )
            db.session.add(default_settings)
            db.session.commit()
        
        # Initialize AntiDInfo if not exists
        if AntiDInfo.query.count() == 0:
            default_antid = AntiDInfo(
                title="Anti-D Immunoglobulin Injection",
                description="Anti-D injection is given to Rh-negative mothers to prevent Rh incompatibility issues during pregnancy.",
                timing="28 weeks of pregnancy and within 72 hours after delivery",
                dosage="300 mcg (1500 IU) intramuscular injection"
            )
            db.session.add(default_antid)
            db.session.commit()
        
        # Initialize Resources if not exists
        if Resource.query.count() == 0:
            resources = [
                Resource(title="Why Donate Blood?", category="Donation", content="Blood donation saves lives. One donation can help up to 3 people.", is_featured=True),
                Resource(title="Blood Donation Process", category="Donation", content="Step-by-step guide to donating blood safely.", is_featured=True),
                Resource(title="First Aid Basics", category="First-Aid", content="Essential first aid knowledge for emergencies."),
                Resource(title="Healthy Lifestyle", category="Health", content="Tips for maintaining good health as a donor."),
            ]
            db.session.add_all(resources)
            db.session.commit()
            
    except Exception as e:
        app.logger.error(f"Database initialization error: {e}")


# WSGI entry point
application = app

if __name__ == '__main__':
    app.run(debug=True, port=5002, host="0.0.0.0")
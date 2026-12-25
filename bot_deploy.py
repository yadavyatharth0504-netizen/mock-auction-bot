import asyncio
import json
import os
import sqlite3
import time
import uuid
from typing import Dict, List, Optional, Tuple
from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters,
    ContextTypes,
)
from telegram.constants import ParseMode
from aiohttp import web

DATABASE_URL = os.getenv("DATABASE_URL", "")
PORT = int(os.getenv("PORT", "8080"))

# ==============================================================================
# CONFIGURATION
# ==============================================================================
BOT_TOKEN = "9130227931:AAEUsragF2zlDZIvy7fy9cH1dH_iJh-l_QQ"
SUPER_ADMIN_ID = 8535673930
DB_PATH = "auction_bot.db"

IPL_TEAMS = ["CSK", "MI", "RCB", "KKR", "SRH", "RR", "DC", "PBKS", "GT", "LSG"]
WPL_TEAMS = ["MI-W", "DC-W", "RCB-W", "UPW", "GG"]

# ==============================================================================
# EMBEDDED 337 PLAYERS DATA (249 IPL + 88 WPL — IPL 2027 & WPL UPDATE)
# ==============================================================================
EMBEDDED_PLAYERS = [
  {
    "id": 51,
    "name": "Vaibhav Suryavanshi",
    "role": "Batter",
    "base_price": 4.0,
    "nationality": "Indian",
    "set": 1,
    "set_name": "IPL Set 1 (4 Cr)",
    "league": "IPL"
  },
  {
    "id": 77,
    "name": "Subhman Gill",
    "role": "Batter",
    "base_price": 4.0,
    "nationality": "Indian",
    "set": 1,
    "set_name": "IPL Set 1 (4 Cr)",
    "league": "IPL"
  },
  {
    "id": 76,
    "name": "Sai Sudarshan",
    "role": "Batter",
    "base_price": 4.0,
    "nationality": "Indian",
    "set": 1,
    "set_name": "IPL Set 1 (4 Cr)",
    "league": "IPL"
  },
  {
    "id": 18,
    "name": "Virat Kohli",
    "role": "Batter",
    "base_price": 4.0,
    "nationality": "Indian",
    "set": 1,
    "set_name": "IPL Set 1 (4 Cr)",
    "league": "IPL"
  },
  {
    "id": 52,
    "name": "Yashshvi Jaiswal",
    "role": "Batter",
    "base_price": 4.0,
    "nationality": "Indian",
    "set": 1,
    "set_name": "IPL Set 1 (4 Cr)",
    "league": "IPL"
  },
  {
    "id": 102,
    "name": "Priyansh Arya",
    "role": "Batter",
    "base_price": 4.0,
    "nationality": "Indian",
    "set": 1,
    "set_name": "IPL Set 1 (4 Cr)",
    "league": "IPL"
  },
  {
    "id": 45,
    "name": "Rohit Sharma",
    "role": "Batter",
    "base_price": 4.0,
    "nationality": "Indian",
    "set": 1,
    "set_name": "IPL Set 1 (4 Cr)",
    "league": "IPL"
  },
  {
    "id": 203,
    "name": "Ruturaj Gaikwad",
    "role": "Batter",
    "base_price": 4.0,
    "nationality": "Indian",
    "set": 1,
    "set_name": "IPL Set 1 (4 Cr)",
    "league": "IPL"
  },
  {
    "id": 2,
    "name": "Devdutt Paddikal",
    "role": "Batter",
    "base_price": 4.0,
    "nationality": "Indian",
    "set": 1,
    "set_name": "IPL Set 1 (4 Cr)",
    "league": "IPL"
  },
  {
    "id": 104,
    "name": "Shreyas Iyer",
    "role": "Batter",
    "base_price": 4.0,
    "nationality": "Indian",
    "set": 1,
    "set_name": "IPL Set 1 (4 Cr)",
    "league": "IPL"
  },
  {
    "id": 3,
    "name": "Rajat Patidar",
    "role": "Batter",
    "base_price": 4.0,
    "nationality": "Indian",
    "set": 1,
    "set_name": "IPL Set 1 (4 Cr)",
    "league": "IPL"
  },
  {
    "id": 201,
    "name": "Ayush Mhatre",
    "role": "Batter",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 1,
    "set_name": "IPL Set 1 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 27,
    "name": "Naman Dhir",
    "role": "Batter",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 1,
    "set_name": "IPL Set 1 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 28,
    "name": "Suryakumar Yadav",
    "role": "Batter",
    "base_price": 4.0,
    "nationality": "Indian",
    "set": 1,
    "set_name": "IPL Set 1 (4 Cr)",
    "league": "IPL"
  },
  {
    "id": 29,
    "name": "Tilak Verma",
    "role": "Batter",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 1,
    "set_name": "IPL Set 1 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 151,
    "name": "Kl Rahul",
    "role": "Wicketkeeper",
    "base_price": 4.0,
    "nationality": "Indian",
    "set": 2,
    "set_name": "IPL Set 2 (4 Cr)",
    "league": "IPL"
  },
  {
    "id": 101,
    "name": "Prabhsimran Singh",
    "role": "Wicketkeeper",
    "base_price": 4.0,
    "nationality": "Indian",
    "set": 2,
    "set_name": "IPL Set 2 (4 Cr)",
    "league": "IPL"
  },
  {
    "id": 202,
    "name": "Sanju Samson",
    "role": "Wicketkeeper",
    "base_price": 4.0,
    "nationality": "Indian",
    "set": 2,
    "set_name": "IPL Set 2 (4 Cr)",
    "league": "IPL"
  },
  {
    "id": 128,
    "name": "Ishan Kishan",
    "role": "Wicketkeeper",
    "base_price": 4.0,
    "nationality": "Indian",
    "set": 2,
    "set_name": "IPL Set 2 (4 Cr)",
    "league": "IPL"
  },
  {
    "id": 53,
    "name": "Dhruv Jurel",
    "role": "Wicketkeeper",
    "base_price": 4.0,
    "nationality": "Indian",
    "set": 2,
    "set_name": "IPL Set 2 (4 Cr)",
    "league": "IPL"
  },
  {
    "id": 153,
    "name": "Rishabh Pant",
    "role": "Wicketkeeper",
    "base_price": 4.0,
    "nationality": "Indian",
    "set": 2,
    "set_name": "IPL Set 2 (4 Cr)",
    "league": "IPL"
  },
  {
    "id": 178,
    "name": "Angkrish Raghuvanshi",
    "role": "Wicketkeeper",
    "base_price": 4.0,
    "nationality": "Indian",
    "set": 2,
    "set_name": "IPL Set 2 (4 Cr)",
    "league": "IPL"
  },
  {
    "id": 26,
    "name": "Ryan Rickleton",
    "role": "Wicketkeeper",
    "base_price": 4.0,
    "nationality": "Foreigner",
    "set": 2,
    "set_name": "IPL Set 2 (4 Cr)",
    "league": "IPL"
  },
  {
    "id": 226,
    "name": "Josh Inglis",
    "role": "Wicketkeeper",
    "base_price": 4.0,
    "nationality": "Foreigner",
    "set": 2,
    "set_name": "IPL Set 2 (4 Cr)",
    "league": "IPL"
  },
  {
    "id": 176,
    "name": "Fin Allen",
    "role": "Wicketkeeper",
    "base_price": 4.0,
    "nationality": "Foreigner",
    "set": 2,
    "set_name": "IPL Set 2 (4 Cr)",
    "league": "IPL"
  },
  {
    "id": 1,
    "name": "Phil Salt",
    "role": "Wicketkeeper",
    "base_price": 4.0,
    "nationality": "Foreigner",
    "set": 2,
    "set_name": "IPL Set 2 (4 Cr)",
    "league": "IPL"
  },
  {
    "id": 78,
    "name": "Jos Butter",
    "role": "Wicketkeeper",
    "base_price": 4.0,
    "nationality": "Foreigner",
    "set": 2,
    "set_name": "IPL Set 2 (4 Cr)",
    "league": "IPL"
  },
  {
    "id": 129,
    "name": "Henrich Klassen",
    "role": "Wicketkeeper",
    "base_price": 4.0,
    "nationality": "Foreigner",
    "set": 2,
    "set_name": "IPL Set 2 (4 Cr)",
    "league": "IPL"
  },
  {
    "id": 229,
    "name": "Nicholas Pooran",
    "role": "Wicketkeeper",
    "base_price": 4.0,
    "nationality": "Foreigner",
    "set": 2,
    "set_name": "IPL Set 2 (4 Cr)",
    "league": "IPL"
  },
  {
    "id": 127,
    "name": "Shai Hope",
    "role": "Wicketkeeper",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 2,
    "set_name": "IPL Set 2 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 126,
    "name": "Abhishek Sharma",
    "role": "Allrounder",
    "base_price": 4.0,
    "nationality": "Indian",
    "set": 3,
    "set_name": "IPL Set 3 (4 Cr)",
    "league": "IPL"
  },
  {
    "id": 55,
    "name": "Riyan Parag",
    "role": "Allrounder",
    "base_price": 4.0,
    "nationality": "Indian",
    "set": 3,
    "set_name": "IPL Set 3 (4 Cr)",
    "league": "IPL"
  },
  {
    "id": 154,
    "name": "Axar Patel",
    "role": "Allrounder",
    "base_price": 4.0,
    "nationality": "Indian",
    "set": 3,
    "set_name": "IPL Set 3 (4 Cr)",
    "league": "IPL"
  },
  {
    "id": 54,
    "name": "Ravindra Jadeja",
    "role": "Allrounder",
    "base_price": 4.0,
    "nationality": "Indian",
    "set": 3,
    "set_name": "IPL Set 3 (4 Cr)",
    "league": "IPL"
  },
  {
    "id": 130,
    "name": "Nitish Kumar Reddy",
    "role": "Allrounder",
    "base_price": 4.0,
    "nationality": "Indian",
    "set": 3,
    "set_name": "IPL Set 3 (4 Cr)",
    "league": "IPL"
  },
  {
    "id": 105,
    "name": "Hardik Pandya",
    "role": "Allrounder",
    "base_price": 4.0,
    "nationality": "Indian",
    "set": 3,
    "set_name": "IPL Set 3 (4 Cr)",
    "league": "IPL"
  },
  {
    "id": 6,
    "name": "Krunal Pandya",
    "role": "Allrounder",
    "base_price": 4.0,
    "nationality": "Indian",
    "set": 3,
    "set_name": "IPL Set 3 (4 Cr)",
    "league": "IPL"
  },
  {
    "id": 228,
    "name": "Aiden Markram",
    "role": "Allrounder",
    "base_price": 4.0,
    "nationality": "Foreigner",
    "set": 3,
    "set_name": "IPL Set 3 (4 Cr)",
    "league": "IPL"
  },
  {
    "id": 103,
    "name": "Cooper Conolly",
    "role": "Allrounder",
    "base_price": 4.0,
    "nationality": "Foreigner",
    "set": 3,
    "set_name": "IPL Set 3 (4 Cr)",
    "league": "IPL"
  },
  {
    "id": 179,
    "name": "Cameron Green",
    "role": "Allrounder",
    "base_price": 4.0,
    "nationality": "Foreigner",
    "set": 3,
    "set_name": "IPL Set 3 (4 Cr)",
    "league": "IPL"
  },
  {
    "id": 230,
    "name": "Sam Curran",
    "role": "Allrounder",
    "base_price": 4.0,
    "nationality": "Foreigner",
    "set": 3,
    "set_name": "IPL Set 3 (4 Cr)",
    "league": "IPL"
  },
  {
    "id": 207,
    "name": "Jamie Overton",
    "role": "Allrounder",
    "base_price": 4.0,
    "nationality": "Foreigner",
    "set": 3,
    "set_name": "IPL Set 3 (4 Cr)",
    "league": "IPL"
  },
  {
    "id": 177,
    "name": "Ben Stokes",
    "role": "Allrounder",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 3,
    "set_name": "IPL Set 3 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 81,
    "name": "Jason Holder",
    "role": "Allrounder",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 3,
    "set_name": "IPL Set 3 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 227,
    "name": "Ayush Badoni",
    "role": "Allrounder",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 3,
    "set_name": "IPL Set 3 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 10,
    "name": "Bhuvneshwar Kumar",
    "role": "Bowler",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 4,
    "set_name": "IPL Set 4 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 85,
    "name": "Mohammad Siraj",
    "role": "Bowler",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 4,
    "set_name": "IPL Set 4 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 86,
    "name": "Prasiddh Krishna",
    "role": "Bowler",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 4,
    "set_name": "IPL Set 4 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 33,
    "name": "Arshdeep Singh",
    "role": "Bowler",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 4,
    "set_name": "IPL Set 4 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 34,
    "name": "Jasprit Bumrah",
    "role": "Bowler",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 4,
    "set_name": "IPL Set 4 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 209,
    "name": "Anshul Kamboj",
    "role": "Bowler",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 4,
    "set_name": "IPL Set 4 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 183,
    "name": "Harshit Rana",
    "role": "Bowler",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 4,
    "set_name": "IPL Set 4 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 137,
    "name": "Sakib Hussain",
    "role": "Bowler",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 4,
    "set_name": "IPL Set 4 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 7,
    "name": "Rasikh Dar",
    "role": "Bowler",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 4,
    "set_name": "IPL Set 4 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 185,
    "name": "Kartik Tyagi",
    "role": "Bowler",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 4,
    "set_name": "IPL Set 4 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 60,
    "name": "Brijesh Sharma",
    "role": "Bowler",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 4,
    "set_name": "IPL Set 4 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 236,
    "name": "Prince Yadav",
    "role": "Bowler",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 4,
    "set_name": "IPL Set 4 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 160,
    "name": "Mukesh Kumar",
    "role": "Bowler",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 4,
    "set_name": "IPL Set 4 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 84,
    "name": "Kagiso Rabada",
    "role": "Bowler",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 5,
    "set_name": "IPL Set 5 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 58,
    "name": "Jofra Archer",
    "role": "Bowler",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 5,
    "set_name": "IPL Set 5 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 9,
    "name": "Josh Hazelwood",
    "role": "Bowler",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 5,
    "set_name": "IPL Set 5 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 134,
    "name": "Pat Cummins",
    "role": "Bowler",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 5,
    "set_name": "IPL Set 5 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 161,
    "name": "Lungi Ngidi",
    "role": "Bowler",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 5,
    "set_name": "IPL Set 5 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 35,
    "name": "Matheesha Pathirana",
    "role": "Bowler",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 5,
    "set_name": "IPL Set 5 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 136,
    "name": "Eshan Malinga",
    "role": "Bowler",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 5,
    "set_name": "IPL Set 5 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 59,
    "name": "Nandre Burger",
    "role": "Bowler",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 5,
    "set_name": "IPL Set 5 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 111,
    "name": "Trent Boult",
    "role": "Bowler",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 5,
    "set_name": "IPL Set 5 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 187,
    "name": "Varun Chakravarti",
    "role": "Bowler",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 5,
    "set_name": "IPL Set 5 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 112,
    "name": "Yuzvendra Chahal",
    "role": "Bowler",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 5,
    "set_name": "IPL Set 5 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 237,
    "name": "Kuldeep Yadav",
    "role": "Bowler",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 5,
    "set_name": "IPL Set 5 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 11,
    "name": "Suyash Sharma",
    "role": "Bowler",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 5,
    "set_name": "IPL Set 5 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 61,
    "name": "Yash Raj Punja",
    "role": "Bowler",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 5,
    "set_name": "IPL Set 5 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 210,
    "name": "Noor Ahmad",
    "role": "Bowler",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 5,
    "set_name": "IPL Set 5 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 83,
    "name": "Rashid Khan",
    "role": "Bowler",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 5,
    "set_name": "IPL Set 5 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 184,
    "name": "Sunil Narine",
    "role": "Bowler",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 5,
    "set_name": "IPL Set 5 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 204,
    "name": "Urvil Patel",
    "role": "Wicketkeeper",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 6,
    "set_name": "IPL Set 6 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 5,
    "name": "Jitesh Sharma",
    "role": "Wicketkeeper",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 6,
    "set_name": "IPL Set 6 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 132,
    "name": "Salil Arora",
    "role": "Wicketkeeper",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 6,
    "set_name": "IPL Set 6 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 56,
    "name": "Donovan Ferreira",
    "role": "Wicketkeeper",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 6,
    "set_name": "IPL Set 6 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 155,
    "name": "Tristan Stubbs",
    "role": "Wicketkeeper",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 6,
    "set_name": "IPL Set 6 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 232,
    "name": "Mukul Choudhary",
    "role": "Wicketkeeper",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 6,
    "set_name": "IPL Set 6 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 213,
    "name": "Sarfaraz Khan",
    "role": "Wicketkeeper",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 6,
    "set_name": "IPL Set 6 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 231,
    "name": "Siddharth Joon",
    "role": "Wicketkeeper",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 6,
    "set_name": "IPL Set 6 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 138,
    "name": "Abhishek Porel",
    "role": "Wicketkeeper",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 6,
    "set_name": "IPL Set 6 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 214,
    "name": "Kartik Sharma",
    "role": "Wicketkeeper",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 6,
    "set_name": "IPL Set 6 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 180,
    "name": "Rinku Singh",
    "role": "Batter",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 7,
    "set_name": "IPL Set 7 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 108,
    "name": "Shashank Singh",
    "role": "Batter",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 7,
    "set_name": "IPL Set 7 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 157,
    "name": "Ashutosh Sharma",
    "role": "Batter",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 7,
    "set_name": "IPL Set 7 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 131,
    "name": "Aniket Verma",
    "role": "Batter",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 7,
    "set_name": "IPL Set 7 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 80,
    "name": "Suryansh Shegde",
    "role": "Batter",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 7,
    "set_name": "IPL Set 7 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 182,
    "name": "Ramandeep Singh",
    "role": "Batter",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 7,
    "set_name": "IPL Set 7 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 205,
    "name": "Dewald Brevis",
    "role": "Batter",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 7,
    "set_name": "IPL Set 7 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 4,
    "name": "Tim David",
    "role": "Batter",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 7,
    "set_name": "IPL Set 7 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 31,
    "name": "Sherfane Rutherford",
    "role": "Batter",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 7,
    "set_name": "IPL Set 7 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 156,
    "name": "David Miller",
    "role": "Batter",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 7,
    "set_name": "IPL Set 7 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 181,
    "name": "Nehal Wadhera",
    "role": "Batter",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 7,
    "set_name": "IPL Set 7 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 65,
    "name": "Shubham Dube",
    "role": "Batter",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 7,
    "set_name": "IPL Set 7 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 152,
    "name": "Prithvi Shaw",
    "role": "Batter",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 7,
    "set_name": "IPL Set 7 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 165,
    "name": "Sameer Rizvi",
    "role": "Batter",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 7,
    "set_name": "IPL Set 7 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 238,
    "name": "Abdul Samad",
    "role": "Batter",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 7,
    "set_name": "IPL Set 7 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 133,
    "name": "S Ravinchandran",
    "role": "Batter",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 7,
    "set_name": "IPL Set 7 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 87,
    "name": "Glenn Phillips",
    "role": "Batter",
    "base_price": 1.0,
    "nationality": "Foreigner",
    "set": 7,
    "set_name": "IPL Set 7 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 79,
    "name": "Washington Sundar",
    "role": "Allrounder",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 8,
    "set_name": "IPL Set 8 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 206,
    "name": "Shivam Dube",
    "role": "Allrounder",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 8,
    "set_name": "IPL Set 8 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 82,
    "name": "Rahul Tewatiya",
    "role": "Allrounder",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 8,
    "set_name": "IPL Set 8 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 30,
    "name": "Will Jacks",
    "role": "Allrounder",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 8,
    "set_name": "IPL Set 8 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 107,
    "name": "Marcus Stoinis",
    "role": "Allrounder",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 8,
    "set_name": "IPL Set 8 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 8,
    "name": "Romario Shepherd",
    "role": "Allrounder",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 8,
    "set_name": "IPL Set 8 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 57,
    "name": "Dasun Shanaka",
    "role": "Allrounder",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 8,
    "set_name": "IPL Set 8 (2 Cr)",
    "league": "IPL"
  },
  {
    "id": 158,
    "name": "Vipraj Nigam",
    "role": "Allrounder",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 8,
    "set_name": "IPL Set 8 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 233,
    "name": "Shahbaz Ahmad",
    "role": "Allrounder",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 8,
    "set_name": "IPL Set 8 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 106,
    "name": "Azamtullah Omarzai",
    "role": "Allrounder",
    "base_price": 1.0,
    "nationality": "Foreigner",
    "set": 8,
    "set_name": "IPL Set 8 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 39,
    "name": "Mitchell Santner",
    "role": "Allrounder",
    "base_price": 1.0,
    "nationality": "Foreigner",
    "set": 8,
    "set_name": "IPL Set 8 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 16,
    "name": "Venktesh Iyer",
    "role": "Allrounder",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 8,
    "set_name": "IPL Set 8 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 162,
    "name": "Madhav Tiwari",
    "role": "Allrounder",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 8,
    "set_name": "IPL Set 8 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 223,
    "name": "Prashant Veer",
    "role": "Allrounder",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 8,
    "set_name": "IPL Set 8 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 208,
    "name": "Akeal Hossien",
    "role": "Allrounder",
    "base_price": 1.0,
    "nationality": "Foreigner",
    "set": 8,
    "set_name": "IPL Set 8 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 190,
    "name": "Rovman Powell",
    "role": "Allrounder",
    "base_price": 1.0,
    "nationality": "Foreigner",
    "set": 8,
    "set_name": "IPL Set 8 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 234,
    "name": "Deepak Chahar",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 9,
    "set_name": "IPL Set 9 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 235,
    "name": "Mohsin Khan",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 9,
    "set_name": "IPL Set 9 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 211,
    "name": "Tushar Deshpande",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 9,
    "set_name": "IPL Set 9 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 32,
    "name": "Shardul Thakur",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 9,
    "set_name": "IPL Set 9 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 110,
    "name": "Gurnoor Singh Brar",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 9,
    "set_name": "IPL Set 9 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 186,
    "name": "Saurabh Dubey",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 9,
    "set_name": "IPL Set 9 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 140,
    "name": "Khaleel Ahmed",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 9,
    "set_name": "IPL Set 9 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 139,
    "name": "T Natrajan",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 9,
    "set_name": "IPL Set 9 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 36,
    "name": "Raghu Sharma",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 9,
    "set_name": "IPL Set 9 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 135,
    "name": "Shivang Kumar",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 9,
    "set_name": "IPL Set 9 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 212,
    "name": "Avesh Khan",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 9,
    "set_name": "IPL Set 9 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 215,
    "name": "Mukesh Choudhary",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 9,
    "set_name": "IPL Set 9 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 62,
    "name": "Sushant Mishra",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 9,
    "set_name": "IPL Set 9 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 63,
    "name": "Mohammad Shami",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 9,
    "set_name": "IPL Set 9 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 244,
    "name": "Mayank Yadav",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 9,
    "set_name": "IPL Set 9 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 147,
    "name": "Bailapudi Yeswanth",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 10,
    "set_name": "IPL Set 10 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 89,
    "name": "Harshal Patel",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 10,
    "set_name": "IPL Set 10 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 19,
    "name": "Yash Dayal",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 10,
    "set_name": "IPL Set 10 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 145,
    "name": "Praful Hinge",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 10,
    "set_name": "IPL Set 10 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 115,
    "name": "Vijay Kumar Vyshak",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 10,
    "set_name": "IPL Set 10 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 90,
    "name": "Arshad Khan",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 10,
    "set_name": "IPL Set 10 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 194,
    "name": "Vaibhav Arora",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 10,
    "set_name": "IPL Set 10 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 116,
    "name": "Akash Deep",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 10,
    "set_name": "IPL Set 10 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 88,
    "name": "Ashok Sharma",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 10,
    "set_name": "IPL Set 10 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 216,
    "name": "Gurjanpreet Singh",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 10,
    "set_name": "IPL Set 10 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 37,
    "name": "Ashwini Kumar",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 10,
    "set_name": "IPL Set 10 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 68,
    "name": "Sandeep Sharma",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 10,
    "set_name": "IPL Set 10 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 159,
    "name": "Sonny Baker",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Foreigner",
    "set": 11,
    "set_name": "IPL Set 11 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 113,
    "name": "Xavier Bartlett",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Foreigner",
    "set": 11,
    "set_name": "IPL Set 11 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 94,
    "name": "Anrich Nortje",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Foreigner",
    "set": 11,
    "set_name": "IPL Set 11 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 66,
    "name": "Nahid Rana",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Foreigner",
    "set": 11,
    "set_name": "IPL Set 11 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 38,
    "name": "Corbin Bosch",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Foreigner",
    "set": 11,
    "set_name": "IPL Set 11 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 12,
    "name": "Jacob Duffy",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Foreigner",
    "set": 11,
    "set_name": "IPL Set 11 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 144,
    "name": "Nathan Ellis",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Foreigner",
    "set": 11,
    "set_name": "IPL Set 11 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 92,
    "name": "Sai Kishore",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 11,
    "set_name": "IPL Set 11 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 188,
    "name": "Anukul Roy",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 11,
    "set_name": "IPL Set 11 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 142,
    "name": "Harsh Dubey",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 11,
    "set_name": "IPL Set 11 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 64,
    "name": "Ravi Bishnoi",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 11,
    "set_name": "IPL Set 11 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 243,
    "name": "Digvesh Singh Rathi",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 11,
    "set_name": "IPL Set 11 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 167,
    "name": "Zeeshan Ansari",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 11,
    "set_name": "IPL Set 11 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 220,
    "name": "Shreyash Gopal",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 11,
    "set_name": "IPL Set 11 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 114,
    "name": "Harpreet Brar",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 11,
    "set_name": "IPL Set 11 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 218,
    "name": "Rahul Chahar",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 11,
    "set_name": "IPL Set 11 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 168,
    "name": "Jaydev Unadkat",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 11,
    "set_name": "IPL Set 11 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 239,
    "name": "Akash Singh",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 11,
    "set_name": "IPL Set 11 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 17,
    "name": "Abhinandan Singh",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 11,
    "set_name": "IPL Set 11 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 121,
    "name": "Yash Thakur",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 11,
    "set_name": "IPL Set 11 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 249,
    "name": "Spencer Johnson",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Foreigner",
    "set": 12,
    "set_name": "IPL Set 12 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 164,
    "name": "Kyle Jamieson",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Foreigner",
    "set": 12,
    "set_name": "IPL Set 12 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 117,
    "name": "Ben Dwarshuis",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Foreigner",
    "set": 12,
    "set_name": "IPL Set 12 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 250,
    "name": "Dushmantha Chameera",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Foreigner",
    "set": 12,
    "set_name": "IPL Set 12 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 20,
    "name": "Nuwan Thusara",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Foreigner",
    "set": 12,
    "set_name": "IPL Set 12 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 141,
    "name": "Brydon Carse",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Foreigner",
    "set": 12,
    "set_name": "IPL Set 12 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 170,
    "name": "Mahli Beardman",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Foreigner",
    "set": 12,
    "set_name": "IPL Set 12 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 200,
    "name": "Shamar Joseph",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Foreigner",
    "set": 12,
    "set_name": "IPL Set 12 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 124,
    "name": "Richard Gleeson",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Foreigner",
    "set": 12,
    "set_name": "IPL Set 12 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 73,
    "name": "Jj Basson",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Foreigner",
    "set": 12,
    "set_name": "IPL Set 12 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 13,
    "name": "Shahrukh Khan",
    "role": "Batter",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 13,
    "set_name": "IPL Set 13 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 189,
    "name": "Manish Pandey",
    "role": "Batter",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 13,
    "set_name": "IPL Set 13 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 146,
    "name": "Shimron Hetmyre",
    "role": "Batter",
    "base_price": 1.0,
    "nationality": "Foreigner",
    "set": 13,
    "set_name": "IPL Set 13 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 245,
    "name": "Uday Saharan",
    "role": "Batter",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 13,
    "set_name": "IPL Set 13 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 174,
    "name": "Sahil Parakh",
    "role": "Batter",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 13,
    "set_name": "IPL Set 13 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 240,
    "name": "Akshat Raghuvanshi",
    "role": "Batter",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 13,
    "set_name": "IPL Set 13 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 172,
    "name": "Ashwin Hebbar",
    "role": "Batter",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 13,
    "set_name": "IPL Set 13 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 74,
    "name": "Pukhraj Mann",
    "role": "Batter",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 13,
    "set_name": "IPL Set 13 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 75,
    "name": "Kodimela Himateja",
    "role": "Batter",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 13,
    "set_name": "IPL Set 13 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 42,
    "name": "Rahul Kumar",
    "role": "Batter",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 13,
    "set_name": "IPL Set 13 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 246,
    "name": "Rohan Rana",
    "role": "Batter",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 13,
    "set_name": "IPL Set 13 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 46,
    "name": "Krish Bhagat",
    "role": "Batter",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 13,
    "set_name": "IPL Set 13 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 69,
    "name": "Aman Rao",
    "role": "Batter",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 13,
    "set_name": "IPL Set 13 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 199,
    "name": "Rahul Tripathi",
    "role": "Batter",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 13,
    "set_name": "IPL Set 13 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 222,
    "name": "Nitish Rana",
    "role": "Batter",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 13,
    "set_name": "IPL Set 13 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 118,
    "name": "Musheer Khan",
    "role": "Batter",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 13,
    "set_name": "IPL Set 13 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 93,
    "name": "Tom Banton",
    "role": "Batter",
    "base_price": 0.5,
    "nationality": "Foreigner",
    "set": 13,
    "set_name": "IPL Set 13 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 171,
    "name": "Paul Walter",
    "role": "Batter",
    "base_price": 0.5,
    "nationality": "Foreigner",
    "set": 13,
    "set_name": "IPL Set 13 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 15,
    "name": "Jorden Cox",
    "role": "Batter",
    "base_price": 0.5,
    "nationality": "Foreigner",
    "set": 13,
    "set_name": "IPL Set 13 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 193,
    "name": "Tim Seifert",
    "role": "Wicketkeeper",
    "base_price": 1.0,
    "nationality": "Foreigner",
    "set": 14,
    "set_name": "IPL Set 14 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 40,
    "name": "Quinton De Kock",
    "role": "Wicketkeeper",
    "base_price": 1.0,
    "nationality": "Foreigner",
    "set": 14,
    "set_name": "IPL Set 14 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 67,
    "name": "Lhuandre Pretorious",
    "role": "Wicketkeeper",
    "base_price": 0.5,
    "nationality": "Foreigner",
    "set": 14,
    "set_name": "IPL Set 14 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 95,
    "name": "Anuj Rawat",
    "role": "Wicketkeeper",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 14,
    "set_name": "IPL Set 14 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 150,
    "name": "Ravi Singh",
    "role": "Wicketkeeper",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 14,
    "set_name": "IPL Set 14 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 109,
    "name": "Tejashvi Dahiya",
    "role": "Wicketkeeper",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 14,
    "set_name": "IPL Set 14 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 47,
    "name": "Sdnv Prasad",
    "role": "Wicketkeeper",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 14,
    "set_name": "IPL Set 14 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 125,
    "name": "Aman Khan",
    "role": "Wicketkeeper",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 14,
    "set_name": "IPL Set 14 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 96,
    "name": "Kumar Kushagra",
    "role": "Wicketkeeper",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 14,
    "set_name": "IPL Set 14 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 120,
    "name": "Vishnu Vinod",
    "role": "Wicketkeeper",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 14,
    "set_name": "IPL Set 14 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 71,
    "name": "Vikalp Tiwari",
    "role": "Allrounder",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 15,
    "set_name": "IPL Set 15 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 224,
    "name": "Samant Jakhar",
    "role": "Allrounder",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 15,
    "set_name": "IPL Set 15 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 217,
    "name": "Jack Edwards",
    "role": "Allrounder",
    "base_price": 1.0,
    "nationality": "Foreigner",
    "set": 15,
    "set_name": "IPL Set 15 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 149,
    "name": "Rachin Ravindra",
    "role": "Allrounder",
    "base_price": 1.0,
    "nationality": "Foreigner",
    "set": 15,
    "set_name": "IPL Set 15 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 14,
    "name": "Tom Curran",
    "role": "Allrounder",
    "base_price": 1.0,
    "nationality": "Foreigner",
    "set": 15,
    "set_name": "IPL Set 15 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 72,
    "name": "James Coles",
    "role": "Allrounder",
    "base_price": 1.0,
    "nationality": "Foreigner",
    "set": 15,
    "set_name": "IPL Set 15 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 196,
    "name": "Dan Lawrence",
    "role": "Allrounder",
    "base_price": 1.0,
    "nationality": "Foreigner",
    "set": 15,
    "set_name": "IPL Set 15 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 123,
    "name": "Nikhil Chaudhary",
    "role": "Allrounder",
    "base_price": 1.0,
    "nationality": "Foreigner",
    "set": 15,
    "set_name": "IPL Set 15 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 221,
    "name": "Nathan Smith",
    "role": "Allrounder",
    "base_price": 1.0,
    "nationality": "Foreigner",
    "set": 15,
    "set_name": "IPL Set 15 (1 Cr)",
    "league": "IPL"
  },
  {
    "id": 97,
    "name": "Nishant Sindhu",
    "role": "Allrounder",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 15,
    "set_name": "IPL Set 15 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 41,
    "name": "Raj Angad Bawa",
    "role": "Allrounder",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 15,
    "set_name": "IPL Set 15 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 91,
    "name": "Manav Suthar",
    "role": "Allrounder",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 15,
    "set_name": "IPL Set 15 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 163,
    "name": "Auqib Dar",
    "role": "Allrounder",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 15,
    "set_name": "IPL Set 15 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 241,
    "name": "Arjun Tendulkar",
    "role": "Allrounder",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 15,
    "set_name": "IPL Set 15 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 219,
    "name": "Ramakrishna Ghosh",
    "role": "Allrounder",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 15,
    "set_name": "IPL Set 15 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 166,
    "name": "Tripurana Vijay",
    "role": "Allrounder",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 15,
    "set_name": "IPL Set 15 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 119,
    "name": "Harnoor Pannu",
    "role": "Allrounder",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 16,
    "set_name": "IPL Set 16 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 225,
    "name": "Daksh Kamra",
    "role": "Allrounder",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 16,
    "set_name": "IPL Set 16 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 191,
    "name": "Prashant Solanki",
    "role": "Allrounder",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 16,
    "set_name": "IPL Set 16 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 192,
    "name": "Sarthak Ranjan",
    "role": "Allrounder",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 16,
    "set_name": "IPL Set 16 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 242,
    "name": "Arshin Kulkarni",
    "role": "Allrounder",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 16,
    "set_name": "IPL Set 16 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 44,
    "name": "Divyansh Joshi",
    "role": "Allrounder",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 16,
    "set_name": "IPL Set 16 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 247,
    "name": "Emanjot Singh",
    "role": "Allrounder",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 16,
    "set_name": "IPL Set 16 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 49,
    "name": "Kartik Yadav",
    "role": "Allrounder",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 16,
    "set_name": "IPL Set 16 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 197,
    "name": "Sairaj Patil",
    "role": "Allrounder",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 16,
    "set_name": "IPL Set 16 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 173,
    "name": "Aryaman Singh",
    "role": "Allrounder",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 16,
    "set_name": "IPL Set 16 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 98,
    "name": "Md Kounain Quraishi",
    "role": "Allrounder",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 16,
    "set_name": "IPL Set 16 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 99,
    "name": "Yash Rathod",
    "role": "Allrounder",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 16,
    "set_name": "IPL Set 16 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 169,
    "name": "Sukhdeep Singh Bajwa",
    "role": "Allrounder",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 16,
    "set_name": "IPL Set 16 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 21,
    "name": "Kanishk Chouhan",
    "role": "Allrounder",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 16,
    "set_name": "IPL Set 16 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 22,
    "name": "Vicky Ostwal",
    "role": "Allrounder",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 16,
    "set_name": "IPL Set 16 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 23,
    "name": "Manvanth Kumar",
    "role": "Allrounder",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 16,
    "set_name": "IPL Set 16 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 24,
    "name": "Pratyush Kumar",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 17,
    "set_name": "IPL Set 17 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 25,
    "name": "Badal Rawat",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 17,
    "set_name": "IPL Set 17 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 198,
    "name": "Yudhvir Singh",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 17,
    "set_name": "IPL Set 17 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 143,
    "name": "Krains Fuletra",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 17,
    "set_name": "IPL Set 17 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 195,
    "name": "Onkar Tarmale",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 17,
    "set_name": "IPL Set 17 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 100,
    "name": "Jayant Yadav",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 17,
    "set_name": "IPL Set 17 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 248,
    "name": "Raj Limbani",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 17,
    "set_name": "IPL Set 17 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 43,
    "name": "Jhathavedh Subramanyan",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 17,
    "set_name": "IPL Set 17 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 148,
    "name": "Abhilash Shetty",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 17,
    "set_name": "IPL Set 17 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 122,
    "name": "Kartik Chadha",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 17,
    "set_name": "IPL Set 17 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 48,
    "name": "Navpreet Singh",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 17,
    "set_name": "IPL Set 17 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 175,
    "name": "Vivek Shelar",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 17,
    "set_name": "IPL Set 17 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 70,
    "name": "M Siddharth",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 17,
    "set_name": "IPL Set 17 (0.5 Cr)",
    "league": "IPL"
  },
  {
    "id": 301,
    "name": "Sophie Devine",
    "role": "Allrounder",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 1,
    "set_name": "WPL Set 1 (2 Cr)",
    "league": "WPL"
  },
  {
    "id": 302,
    "name": "Nadine De Klerk",
    "role": "Allrounder",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 1,
    "set_name": "WPL Set 1 (2 Cr)",
    "league": "WPL"
  },
  {
    "id": 303,
    "name": "Nat Sciver Brunt",
    "role": "Allrounder",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 1,
    "set_name": "WPL Set 1 (2 Cr)",
    "league": "WPL"
  },
  {
    "id": 304,
    "name": "Marizanne Kapp",
    "role": "Allrounder",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 1,
    "set_name": "WPL Set 1 (2 Cr)",
    "league": "WPL"
  },
  {
    "id": 305,
    "name": "Chinelle Henry",
    "role": "Allrounder",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 1,
    "set_name": "WPL Set 1 (2 Cr)",
    "league": "WPL"
  },
  {
    "id": 306,
    "name": "Georgia Wareham",
    "role": "Allrounder",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 1,
    "set_name": "WPL Set 1 (2 Cr)",
    "league": "WPL"
  },
  {
    "id": 307,
    "name": "Grace Harris",
    "role": "Allrounder",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 1,
    "set_name": "WPL Set 1 (2 Cr)",
    "league": "WPL"
  },
  {
    "id": 308,
    "name": "Ellyse Perry",
    "role": "Allrounder",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 1,
    "set_name": "WPL Set 1 (2 Cr)",
    "league": "WPL"
  },
  {
    "id": 309,
    "name": "Ashleigh Gardner",
    "role": "Allrounder",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 1,
    "set_name": "WPL Set 1 (2 Cr)",
    "league": "WPL"
  },
  {
    "id": 310,
    "name": "Melie Kerr",
    "role": "Allrounder",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 1,
    "set_name": "WPL Set 1 (2 Cr)",
    "league": "WPL"
  },
  {
    "id": 311,
    "name": "Annabel Sutherland",
    "role": "Allrounder",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 1,
    "set_name": "WPL Set 1 (2 Cr)",
    "league": "WPL"
  },
  {
    "id": 312,
    "name": "Hayle Matthews",
    "role": "Allrounder",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 1,
    "set_name": "WPL Set 1 (2 Cr)",
    "league": "WPL"
  },
  {
    "id": 313,
    "name": "Beth Mooney",
    "role": "Wicketkeeper",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 2,
    "set_name": "WPL Set 2 (2 Cr)",
    "league": "WPL"
  },
  {
    "id": 314,
    "name": "Phoebe Litchfield",
    "role": "Batter",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 2,
    "set_name": "WPL Set 2 (2 Cr)",
    "league": "WPL"
  },
  {
    "id": 315,
    "name": "Laura Wolvaardt",
    "role": "Batter",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 2,
    "set_name": "WPL Set 2 (2 Cr)",
    "league": "WPL"
  },
  {
    "id": 316,
    "name": "Meg Lanning",
    "role": "Batter",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 2,
    "set_name": "WPL Set 2 (2 Cr)",
    "league": "WPL"
  },
  {
    "id": 317,
    "name": "Lauren Bell",
    "role": "Bowler",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 2,
    "set_name": "WPL Set 2 (2 Cr)",
    "league": "WPL"
  },
  {
    "id": 318,
    "name": "Sophie Ecclestone",
    "role": "Bowler",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 2,
    "set_name": "WPL Set 2 (2 Cr)",
    "league": "WPL"
  },
  {
    "id": 319,
    "name": "Shabnim Ismail",
    "role": "Bowler",
    "base_price": 2.0,
    "nationality": "Foreigner",
    "set": 2,
    "set_name": "WPL Set 2 (2 Cr)",
    "league": "WPL"
  },
  {
    "id": 320,
    "name": "Nicola Carey",
    "role": "Allrounder",
    "base_price": 1.0,
    "nationality": "Foreigner",
    "set": 2,
    "set_name": "WPL Set 2 (1 Cr)",
    "league": "WPL"
  },
  {
    "id": 321,
    "name": "Sophie Molineux",
    "role": "Allrounder",
    "base_price": 1.0,
    "nationality": "Foreigner",
    "set": 2,
    "set_name": "WPL Set 2 (1 Cr)",
    "league": "WPL"
  },
  {
    "id": 322,
    "name": "Jess Jonassen",
    "role": "Allrounder",
    "base_price": 1.0,
    "nationality": "Foreigner",
    "set": 2,
    "set_name": "WPL Set 2 (1 Cr)",
    "league": "WPL"
  },
  {
    "id": 323,
    "name": "Georgia Voll",
    "role": "Batter",
    "base_price": 1.0,
    "nationality": "Foreigner",
    "set": 2,
    "set_name": "WPL Set 2 (1 Cr)",
    "league": "WPL"
  },
  {
    "id": 324,
    "name": "Chloe Tryon",
    "role": "Allrounder",
    "base_price": 1.0,
    "nationality": "Foreigner",
    "set": 3,
    "set_name": "WPL Set 3 (1 Cr)",
    "league": "WPL"
  },
  {
    "id": 325,
    "name": "Tara Norris",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Foreigner",
    "set": 3,
    "set_name": "WPL Set 3 (1 Cr)",
    "league": "WPL"
  },
  {
    "id": 326,
    "name": "Kathryn Bryce",
    "role": "Allrounder",
    "base_price": 1.0,
    "nationality": "Foreigner",
    "set": 3,
    "set_name": "WPL Set 3 (1 Cr)",
    "league": "WPL"
  },
  {
    "id": 327,
    "name": "Kim Garth",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Foreigner",
    "set": 3,
    "set_name": "WPL Set 3 (1 Cr)",
    "league": "WPL"
  },
  {
    "id": 328,
    "name": "Orla Prendergast",
    "role": "Allrounder",
    "base_price": 0.5,
    "nationality": "Foreigner",
    "set": 3,
    "set_name": "WPL Set 3 (0.5 Cr)",
    "league": "WPL"
  },
  {
    "id": 329,
    "name": "Kirstie Gordon",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Foreigner",
    "set": 3,
    "set_name": "WPL Set 3 (0.5 Cr)",
    "league": "WPL"
  },
  {
    "id": 330,
    "name": "Lucy Hamilton",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Foreigner",
    "set": 3,
    "set_name": "WPL Set 3 (0.5 Cr)",
    "league": "WPL"
  },
  {
    "id": 331,
    "name": "Shafali Verma",
    "role": "Allrounder",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 4,
    "set_name": "WPL Set 4 (2 Cr)",
    "league": "WPL"
  },
  {
    "id": 332,
    "name": "Deepti Sharma",
    "role": "Allrounder",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 4,
    "set_name": "WPL Set 4 (2 Cr)",
    "league": "WPL"
  },
  {
    "id": 333,
    "name": "Jemimah Rodrigues",
    "role": "Batter",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 4,
    "set_name": "WPL Set 4 (2 Cr)",
    "league": "WPL"
  },
  {
    "id": 334,
    "name": "Smriti Mandhana",
    "role": "Batter",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 4,
    "set_name": "WPL Set 4 (2 Cr)",
    "league": "WPL"
  },
  {
    "id": 335,
    "name": "Harmanpreet Kaur",
    "role": "Batter",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 4,
    "set_name": "WPL Set 4 (2 Cr)",
    "league": "WPL"
  },
  {
    "id": 336,
    "name": "Richa Ghosh",
    "role": "Wicketkeeper",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 4,
    "set_name": "WPL Set 4 (2 Cr)",
    "league": "WPL"
  },
  {
    "id": 337,
    "name": "Amanjot Kaur",
    "role": "Allrounder",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 4,
    "set_name": "WPL Set 4 (2 Cr)",
    "league": "WPL"
  },
  {
    "id": 338,
    "name": "Harleen Deol",
    "role": "Batter",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 4,
    "set_name": "WPL Set 4 (2 Cr)",
    "league": "WPL"
  },
  {
    "id": 339,
    "name": "Bharati Fulmali",
    "role": "Batter",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 4,
    "set_name": "WPL Set 4 (2 Cr)",
    "league": "WPL"
  },
  {
    "id": 340,
    "name": "Sree Charani",
    "role": "Bowler",
    "base_price": 2.0,
    "nationality": "Indian",
    "set": 4,
    "set_name": "WPL Set 4 (2 Cr)",
    "league": "WPL"
  },
  {
    "id": 341,
    "name": "Radha Yadav",
    "role": "Allrounder",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 5,
    "set_name": "WPL Set 5 (1 Cr)",
    "league": "WPL"
  },
  {
    "id": 342,
    "name": "Shreyanka Patil",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 5,
    "set_name": "WPL Set 5 (1 Cr)",
    "league": "WPL"
  },
  {
    "id": 343,
    "name": "Sayali Satghare",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 5,
    "set_name": "WPL Set 5 (1 Cr)",
    "league": "WPL"
  },
  {
    "id": 344,
    "name": "Kiran Navgire",
    "role": "Batter",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 5,
    "set_name": "WPL Set 5 (1 Cr)",
    "league": "WPL"
  },
  {
    "id": 345,
    "name": "Kranti Gaud",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 5,
    "set_name": "WPL Set 5 (1 Cr)",
    "league": "WPL"
  },
  {
    "id": 346,
    "name": "Shikha Pandey",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 5,
    "set_name": "WPL Set 5 (1 Cr)",
    "league": "WPL"
  },
  {
    "id": 347,
    "name": "Asha Sobhana",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 5,
    "set_name": "WPL Set 5 (1 Cr)",
    "league": "WPL"
  },
  {
    "id": 348,
    "name": "Yastika Bhatia",
    "role": "Wicketkeeper",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 5,
    "set_name": "WPL Set 5 (1 Cr)",
    "league": "WPL"
  },
  {
    "id": 349,
    "name": "Renuka Singh Thakur",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 5,
    "set_name": "WPL Set 5 (1 Cr)",
    "league": "WPL"
  },
  {
    "id": 350,
    "name": "Kashvee Gautam",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 5,
    "set_name": "WPL Set 5 (1 Cr)",
    "league": "WPL"
  },
  {
    "id": 351,
    "name": "Sneh Rana",
    "role": "Allrounder",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 5,
    "set_name": "WPL Set 5 (1 Cr)",
    "league": "WPL"
  },
  {
    "id": 352,
    "name": "Pooja Vastrakar",
    "role": "Allrounder",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 5,
    "set_name": "WPL Set 5 (1 Cr)",
    "league": "WPL"
  },
  {
    "id": 353,
    "name": "Sajeevan Sajana",
    "role": "Batter",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 5,
    "set_name": "WPL Set 5 (1 Cr)",
    "league": "WPL"
  },
  {
    "id": 354,
    "name": "Arundhati Reddy",
    "role": "Bowler",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 5,
    "set_name": "WPL Set 5 (1 Cr)",
    "league": "WPL"
  },
  {
    "id": 355,
    "name": "Pratika Rawal",
    "role": "Batter",
    "base_price": 1.0,
    "nationality": "Indian",
    "set": 5,
    "set_name": "WPL Set 5 (1 Cr)",
    "league": "WPL"
  },
  {
    "id": 356,
    "name": "Minnu Mani",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 6,
    "set_name": "WPL Set 6 (0.5 Cr)",
    "league": "WPL"
  },
  {
    "id": 357,
    "name": "Nandni Sharma",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 6,
    "set_name": "WPL Set 6 (0.5 Cr)",
    "league": "WPL"
  },
  {
    "id": 358,
    "name": "Kanika Ahuja",
    "role": "Batter",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 6,
    "set_name": "WPL Set 6 (0.5 Cr)",
    "league": "WPL"
  },
  {
    "id": 359,
    "name": "Prema Rawat",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 6,
    "set_name": "WPL Set 6 (0.5 Cr)",
    "league": "WPL"
  },
  {
    "id": 360,
    "name": "Vrinda Dinesh",
    "role": "Batter",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 6,
    "set_name": "WPL Set 6 (0.5 Cr)",
    "league": "WPL"
  },
  {
    "id": 361,
    "name": "Disha Kasat",
    "role": "Batter",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 6,
    "set_name": "WPL Set 6 (0.5 Cr)",
    "league": "WPL"
  },
  {
    "id": 362,
    "name": "Shweta Sehrawat",
    "role": "Batter",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 6,
    "set_name": "WPL Set 6 (0.5 Cr)",
    "league": "WPL"
  },
  {
    "id": 363,
    "name": "Sanskriti Gupta",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 6,
    "set_name": "WPL Set 6 (0.5 Cr)",
    "league": "WPL"
  },
  {
    "id": 364,
    "name": "Vaishnavi Sharma",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 6,
    "set_name": "WPL Set 6 (0.5 Cr)",
    "league": "WPL"
  },
  {
    "id": 365,
    "name": "G. Kamlini",
    "role": "Batter",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 6,
    "set_name": "WPL Set 6 (0.5 Cr)",
    "league": "WPL"
  },
  {
    "id": 366,
    "name": "Tanuja Kanwar",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 6,
    "set_name": "WPL Set 6 (0.5 Cr)",
    "league": "WPL"
  },
  {
    "id": 367,
    "name": "Anushka Sharma",
    "role": "Batter",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 6,
    "set_name": "WPL Set 6 (0.5 Cr)",
    "league": "WPL"
  },
  {
    "id": 368,
    "name": "Rajeshwari Gayakwad",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 6,
    "set_name": "WPL Set 6 (0.5 Cr)",
    "league": "WPL"
  },
  {
    "id": 369,
    "name": "Niki Prasad",
    "role": "Batter",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 6,
    "set_name": "WPL Set 6 (0.5 Cr)",
    "league": "WPL"
  },
  {
    "id": 370,
    "name": "Uma Kashvi",
    "role": "Allrounder",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 7,
    "set_name": "WPL Set 7 (0.5 Cr)",
    "league": "WPL"
  },
  {
    "id": 371,
    "name": "Nazma Khan",
    "role": "Allrounder",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 7,
    "set_name": "WPL Set 7 (0.5 Cr)",
    "league": "WPL"
  },
  {
    "id": 372,
    "name": "Madiwala Mamatha",
    "role": "Wicketkeeper",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 7,
    "set_name": "WPL Set 7 (0.5 Cr)",
    "league": "WPL"
  },
  {
    "id": 373,
    "name": "Deeya Yadav",
    "role": "Batter",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 7,
    "set_name": "WPL Set 7 (0.5 Cr)",
    "league": "WPL"
  },
  {
    "id": 374,
    "name": "Sushma Verma",
    "role": "Wicketkeeper",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 7,
    "set_name": "WPL Set 7 (0.5 Cr)",
    "league": "WPL"
  },
  {
    "id": 375,
    "name": "Manali Dakshini",
    "role": "Allrounder",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 7,
    "set_name": "WPL Set 7 (0.5 Cr)",
    "league": "WPL"
  },
  {
    "id": 376,
    "name": "Shipra Giri",
    "role": "Wicketkeeper",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 7,
    "set_name": "WPL Set 7 (0.5 Cr)",
    "league": "WPL"
  },
  {
    "id": 377,
    "name": "Sahana Pawar",
    "role": "Allrounder",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 7,
    "set_name": "WPL Set 7 (0.5 Cr)",
    "league": "WPL"
  },
  {
    "id": 378,
    "name": "Simran Shaikh",
    "role": "Batter",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 7,
    "set_name": "WPL Set 7 (0.5 Cr)",
    "league": "WPL"
  },
  {
    "id": 379,
    "name": "Jintimani Kalita",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 7,
    "set_name": "WPL Set 7 (0.5 Cr)",
    "league": "WPL"
  },
  {
    "id": 380,
    "name": "Happy Kumari",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 7,
    "set_name": "WPL Set 7 (0.5 Cr)",
    "league": "WPL"
  },
  {
    "id": 381,
    "name": "Samaira Raghav",
    "role": "Allrounder",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 7,
    "set_name": "WPL Set 7 (0.5 Cr)",
    "league": "WPL"
  },
  {
    "id": 382,
    "name": "Akshita Bhagat",
    "role": "Allrounder",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 7,
    "set_name": "WPL Set 7 (0.5 Cr)",
    "league": "WPL"
  },
  {
    "id": 383,
    "name": "Saanika Chalke",
    "role": "Batter",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 7,
    "set_name": "WPL Set 7 (0.5 Cr)",
    "league": "WPL"
  },
  {
    "id": 384,
    "name": "Rahila Firdous",
    "role": "Wicketkeeper",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 7,
    "set_name": "WPL Set 7 (0.5 Cr)",
    "league": "WPL"
  },
  {
    "id": 385,
    "name": "Latika Inamdar",
    "role": "Wicketkeeper",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 7,
    "set_name": "WPL Set 7 (0.5 Cr)",
    "league": "WPL"
  },
  {
    "id": 386,
    "name": "Bharti Rawal",
    "role": "Bowler",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 7,
    "set_name": "WPL Set 7 (0.5 Cr)",
    "league": "WPL"
  },
  {
    "id": 387,
    "name": "Tejal Hasabnis",
    "role": "Batter",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 7,
    "set_name": "WPL Set 7 (0.5 Cr)",
    "league": "WPL"
  },
  {
    "id": 388,
    "name": "Kumar Prathyoosha",
    "role": "Wicketkeeper",
    "base_price": 0.5,
    "nationality": "Indian",
    "set": 7,
    "set_name": "WPL Set 7 (0.5 Cr)",
    "league": "WPL"
  }
]
def unescape_md(text: str) -> str:
    return str(text).replace("\\_", "_").replace("\\*", "*").replace("\\`", "`") if text else ""

def escape_md(text: str) -> str:
    """Escapes underscores, asterisks, and backticks so Telegram Markdown v1 never breaks."""
    if not text:
        return ""
    return str(text).replace("_", "\\_").replace("*", "\\*").replace("`", "\\`")

# ==============================================================================
# DATABASE SETUP & HELPERS (SUPABASE POSTGRESQL + SQLITE FALLBACK)
# ==============================================================================
def _pg_sql(sql: str) -> str:
    return sql.replace("?", "%s")

def _adapt_sql_and_params(sql: str, params: tuple):
    if not DATABASE_URL:
        return sql, params
    s = sql.strip()
    if s.upper().startswith("INSERT OR REPLACE INTO AUCTIONS"):
        s = _pg_sql(s).replace("INSERT OR REPLACE INTO auctions", "INSERT INTO auctions")
        s += " ON CONFLICT (auction_id) DO UPDATE SET chat_id=EXCLUDED.chat_id, league_type=EXCLUDED.league_type, auctioneer_id=EXCLUDED.auctioneer_id, purse_limit=EXCLUDED.purse_limit, max_players=EXCLUDED.max_players, min_players=EXCLUDED.min_players, max_foreign=EXCLUDED.max_foreign, status=EXCLUDED.status"
        return s, params
    if s.upper().startswith("INSERT OR REPLACE INTO AUCTION_TEAMS"):
        s = _pg_sql(s).replace("INSERT OR REPLACE INTO auction_teams", "INSERT INTO auction_teams")
        s += " ON CONFLICT (auction_id, team_name) DO UPDATE SET owner_id=EXCLUDED.owner_id, owner_name=EXCLUDED.owner_name, remaining_purse=EXCLUDED.remaining_purse"
        return s, params
    if s.upper().startswith("INSERT OR REPLACE INTO AUCTION_PURCHASES"):
        s = _pg_sql(s).replace("INSERT OR REPLACE INTO auction_purchases", "INSERT INTO auction_purchases")
        s += " ON CONFLICT (auction_id, player_id) DO UPDATE SET team_name=EXCLUDED.team_name, sold_price=EXCLUDED.sold_price"
        return s, params
    if s.upper().startswith("INSERT OR REPLACE INTO SCORERS"):
        s = _pg_sql(s).replace("INSERT OR REPLACE INTO scorers", "INSERT INTO scorers")
        s += " ON CONFLICT (user_id) DO UPDATE SET username=EXCLUDED.username"
        return s, params
    if "ON CONFLICT(player_id) DO UPDATE SET" in s:
        s = _pg_sql(s).replace("ON CONFLICT(player_id) DO UPDATE SET", "ON CONFLICT (player_id) DO UPDATE SET")
        s = s.replace("excluded.name", "EXCLUDED.name").replace("excluded.role", "EXCLUDED.role").replace("excluded.base_price", "EXCLUDED.base_price").replace("excluded.nationality", "EXCLUDED.nationality").replace("excluded.set_no", "EXCLUDED.set_no").replace("excluded.set_name", "EXCLUDED.set_name").replace("excluded.league", "EXCLUDED.league")
        return s, params
    return _pg_sql(s), params

class DBWrapper:
    def __init__(self, conn, is_pg: bool):
        self.conn = conn
        self.is_pg = is_pg

    def execute(self, sql: str, params: tuple = ()):
        cur = self.conn.cursor()
        q, p = _adapt_sql_and_params(sql, params)
        cur.execute(q, p)
        return _CursorWrapper(cur, self.is_pg)

    def cursor(self):
        return _CursorWrapper(self.conn.cursor(), self.is_pg)

    def commit(self):
        self.conn.commit()

    def close(self):
        self.conn.close()

class _CursorWrapper:
    def __init__(self, cur, is_pg: bool):
        self.cur = cur
        self.is_pg = is_pg

    def execute(self, sql: str, params: tuple = ()):
        q, p = _adapt_sql_and_params(sql, params)
        self.cur.execute(q, p)
        return self

    def fetchone(self):
        row = self.cur.fetchone()
        if row is None:
            return None
        if self.is_pg and isinstance(row, tuple) and self.cur.description:
            cols = [d[0] for d in self.cur.description]
            return dict(zip(cols, row))
        return row

    def fetchall(self):
        rows = self.cur.fetchall()
        if self.is_pg and self.cur.description:
            cols = [d[0] for d in self.cur.description]
            return [dict(zip(cols, r)) if isinstance(r, tuple) else r for r in rows]
        return rows

def _connect_raw():
    if DATABASE_URL:
        import psycopg2
        conn = psycopg2.connect(DATABASE_URL)
        return conn, True
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn, False

def init_db():
    raw_conn, is_pg = _connect_raw()
    db = DBWrapper(raw_conn, is_pg)
    c = db.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS master_players (
            player_id INTEGER PRIMARY KEY,
            name TEXT,
            role TEXT,
            base_price REAL,
            nationality TEXT,
            set_no INTEGER,
            set_name TEXT,
            league TEXT DEFAULT 'IPL',
            points REAL DEFAULT 0.0
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS scorers (
            user_id BIGINT PRIMARY KEY,
            username TEXT
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS auctions (
            auction_id TEXT PRIMARY KEY,
            chat_id BIGINT,
            league_type TEXT,
            auctioneer_id BIGINT,
            purse_limit REAL,
            max_players INTEGER,
            min_players INTEGER,
            max_foreign INTEGER,
            status TEXT,
            post_trade_enabled INTEGER DEFAULT 0
        )
    """)
    try:
        c.execute("ALTER TABLE auctions ADD COLUMN post_trade_enabled INTEGER DEFAULT 0")
    except Exception:
        try:
            db.conn.rollback()
        except Exception:
            pass
    c.execute("""
        CREATE TABLE IF NOT EXISTS auction_teams (
            auction_id TEXT,
            team_name TEXT,
            owner_id BIGINT,
            owner_name TEXT,
            remaining_purse REAL,
            playing_11 TEXT DEFAULT '[]',
            impact_players TEXT DEFAULT '[]',
            PRIMARY KEY (auction_id, team_name)
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS auction_purchases (
            auction_id TEXT,
            player_id INTEGER,
            team_name TEXT,
            sold_price REAL,
            PRIMARY KEY (auction_id, player_id)
        )
    """)

    for p in EMBEDDED_PLAYERS:
        c.execute("""
            INSERT INTO master_players (player_id, name, role, base_price, nationality, set_no, set_name, league, points)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0.0)
            ON CONFLICT(player_id) DO UPDATE SET
                name=excluded.name,
                role=excluded.role,
                base_price=excluded.base_price,
                nationality=excluded.nationality,
                set_no=excluded.set_no,
                set_name=excluded.set_name,
                league=excluded.league
        """, (p["id"], p["name"], p["role"], p["base_price"], p["nationality"], p["set"], p["set_name"], p.get("league", "IPL")))
    # Remove stale player IDs (e.g. old ID 50) that are no longer in EMBEDDED_PLAYERS
    valid_ids = [p["id"] for p in EMBEDDED_PLAYERS]
    if valid_ids:
        ph = ",".join("?" for _ in valid_ids)
        c.execute(f"DELETE FROM master_players WHERE player_id NOT IN ({ph})", tuple(valid_ids))
    db.commit()
    db.close()

def get_db_connection():
    raw_conn, is_pg = _connect_raw()
    return DBWrapper(raw_conn, is_pg)

# ==============================================================================
# IN-MEMORY LIVE AUCTION & SET11 SESSIONS
# ==============================================================================
class LiveAuction:
    def __init__(self, chat_id: int, league_type: str):
        self.chat_id = chat_id
        self.auction_id = f"AUC-{uuid.uuid4().hex[:6].upper()}"
        self.league_type = league_type  # 'IPL' or 'WPL'
        self.auctioneer_id: Optional[int] = None
        self.auctioneer_name: str = ""
        self.started: bool = False
        self.paused: bool = False
        self.automode: bool = False

        # Conditions (Defaults: 120 Cr, Max 15, Min 11, Max Foreign 6)
        self.purse_limit: float = 120.0
        self.max_players: int = 15
        self.min_players: int = 11
        self.max_foreign: int = 6

        # Teams & Owners: team_name -> {owner_id, owner_name, purse, squad: List[dict]}
        self.teams: Dict[str, dict] = {}
        self.available_teams = IPL_TEAMS.copy() if league_type == "IPL" else WPL_TEAMS.copy()

        self.pending_owner: Optional[Tuple[int, str]] = None
        self.pending_replace_user: Optional[Tuple[int, str]] = None
        self.pending_edit_team: Optional[str] = None
        self.pending_trades: Dict[str, dict] = {}

        self.current_set_no: Optional[int] = None
        self.current_queue: List[dict] = []
        self.sold_player_ids: set = set()
        self.unsold_player_ids: List[int] = []

        self.active_player: Optional[dict] = None
        self.current_bid: float = 0.0
        self.current_bidder_team: Optional[str] = None
        self.bid_history: List[Tuple[str, float, float]] = []
        self.timer_task: Optional[asyncio.Task] = None
        self.active_msg_id: Optional[int] = None

live_auctions: Dict[int, LiveAuction] = {}
post_trades: Dict[str, dict] = {}
pending_saved_replace: Dict[Tuple[int, int], Tuple[str, int, str]] = {}

def _get_auction_row(auction_id: str):
    conn = get_db_connection()
    try:
        return conn.execute("SELECT * FROM auctions WHERE auction_id = ?", (auction_id,)).fetchone()
    finally:
        conn.close()

def _set_post_trade_enabled(auction_id: str, enabled: bool):
    conn = get_db_connection()
    try:
        conn.execute(
            "UPDATE auctions SET post_trade_enabled = ? WHERE auction_id = ?",
            (1 if enabled else 0, auction_id)
        )
        conn.commit()
    finally:
        conn.close()

set11_sessions: Dict[Tuple[int, int], dict] = {}

# ==============================================================================
# HELPER FUNCTIONS FOR CHECKS & CALCULATIONS
# ==============================================================================
async def is_group_admin_or_creator(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    user_id = update.effective_user.id
    if user_id == SUPER_ADMIN_ID:
        return True
    if update.effective_chat.type in ["group", "supergroup"]:
        member = await context.bot.get_chat_member(update.effective_chat.id, user_id)
        return member.status in ["administrator", "creator"]
    return True

def get_user_team(auction: LiveAuction, user_id: int) -> Optional[str]:
    for t_name, info in auction.teams.items():
        if info["owner_id"] == user_id:
            return t_name
    return None


def find_player_master(query: str, league: Optional[str] = None) -> Optional[dict]:
    if not query:
        return None
    q = query.strip().lstrip("#")
    conn = get_db_connection()
    try:
        if q.isdigit():
            pid = int(q)
            if league:
                row = conn.execute(
                    "SELECT * FROM master_players WHERE player_id = ? AND league = ?",
                    (pid, league)
                ).fetchone()
            else:
                row = conn.execute(
                    "SELECT * FROM master_players WHERE player_id = ?",
                    (pid,)
                ).fetchone()
            return dict(row) if row else None

        like_q = f"%{q}%"
        if league:
            rows = conn.execute(
                "SELECT * FROM master_players WHERE LOWER(name) LIKE LOWER(?) AND league = ? ORDER BY player_id ASC",
                (like_q, league)
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM master_players WHERE LOWER(name) LIKE LOWER(?) ORDER BY player_id ASC",
                (like_q,)
            ).fetchall()

        if not rows:
            return None
        for r in rows:
            if r["name"].lower() == q.lower():
                return dict(r)
        return dict(rows[0])
    finally:
        conn.close()

def is_scorer(user_id: int) -> bool:
    if user_id == SUPER_ADMIN_ID:
        return True
    conn = get_db_connection()
    try:
        row = conn.execute("SELECT 1 FROM scorers WHERE user_id = ?", (user_id,)).fetchone()
        return row is not None
    finally:
        conn.close()

def calculate_effective_team_points(playing_11_ids: List[int], impact_ids: List[int]) -> Tuple[float, List[dict], List[str], set]:
    """
    Calculates points for a team's Playing 11 with automatic Impact Player substitution:
    - Max 4 foreigners in Playing 11
    - At least 1 Wicketkeeper in Playing 11
    - Impact player automatically replaces a Playing 11 player if they scored more points,
      without violating the max 4 Foreigner limit or minimum 1 Wicketkeeper rule.
    Returns: (total_points, final_xi_list, substitution_notes, active_counting_ids_set)
    """
    conn = get_db_connection()
    all_ids = playing_11_ids + impact_ids
    if not all_ids:
        conn.close()
        return 0.0, [], [], set()

    placeholders = ",".join("?" for _ in all_ids)
    rows = conn.execute(f"SELECT * FROM master_players WHERE player_id IN ({placeholders})", all_ids).fetchall()
    conn.close()
    p_map = {r["player_id"]: dict(r) for r in rows}

    xi = [p_map[pid] for pid in playing_11_ids if pid in p_map]
    impacts = [p_map[pid] for pid in impact_ids if pid in p_map]

    impacts.sort(key=lambda x: x["points"], reverse=True)
    subs_made = []

    for imp in impacts:
        xi_sorted = sorted(xi, key=lambda x: x["points"])
        for target in xi_sorted:
            if imp["points"] <= target["points"]:
                continue

            temp_xi = [p for p in xi if p["player_id"] != target["player_id"]] + [imp]
            foreign_count = sum(1 for p in temp_xi if p["nationality"].lower() == "foreigner")
            wk_count = sum(1 for p in temp_xi if p["role"].lower() == "wicketkeeper")

            if foreign_count <= 4 and wk_count >= 1:
                xi = temp_xi
                subs_made.append(f"🔄 {escape_md(imp['name'])} ({imp['points']} pts) replaced {escape_md(target['name'])} ({target['points']} pts)")
                break

    total_pts = sum(p["points"] for p in xi)
    counting_ids = {p["player_id"] for p in xi}
    return total_pts, xi, subs_made, counting_ids

# ==============================================================================
# GENERAL & ADMIN COMMANDS
# ==============================================================================
async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_text = (
        "🏏 *MOCK IPL / WPL AUCTION BOT COMMANDS* 🏏\n\n"
        "👥 *General & Owner Commands:*\n"
        "• `/help` - Check all available commands\n"
        "• `/start` - Start setup (Group Admins / Bot Creator)\n"
        "• `/view_set <n>` - View players in Set N (IPL: 1-20, WPL: 1-7)\n"
        "• `/purse` - View remaining purse & squad count for all teams\n"
        "• `/teamlist <team>` - View full squad & role breakdown of any team\n"
        "• `/myteamlist` or `/myteamlist <auction_id>` - View your squad & live points (works in Group & Bot PM)\n"
        "• `/unsold_players` - Check list of all unsold players\n"
        "• `/set11` or `/set11 <auction_id>` - Interactive buttons to select Playing 11 & Impact Players\n"
        "• `/bid <amount>` - Place bid on live player (min +0.5 Cr, max +5.0 Cr, step 0.5 Cr)\n"
        "• `/trade <id or name>` - Put your player up for trade with other owners\n"
        "• `/ranking <auction_id>` - View live fantasy leaderboard with clickable team point buttons\n"
        "• `/top_players` - View top fantasy point scorers\n\n"
        "🔨 *Auctioneer Commands:*\n"
        "• `/change_auctioneer` - Transfer Auctioneer role (Reply/mention user or click button)\n"
        "• `/set_conditions <purse> <max_p> <min_p> <max_f>` - Set custom rules (Default: 120 15 11 6)\n"
        "• `/add_owner` - Reply/mention user to assign a team\n"
        "• `/remove_owner` - Remove an owner (players go to unsold)\n"
        "• `/replace_owner` - Reply/mention new user to replace an existing owner\n"
        "• `/start_auction` - Generate Unique Auction ID & start auction\n"
        "• `/start_set <n>` - Start bidding for Set N\n"
        "• `/newplayer` - Bring next player from current set\n"
        "• `/automode` - Toggle automatic next player (5s delay after sold/unsold)\n"
        "• `/skip_player` - Skip current player\n"
        "• `/bring_player <id or name>` - Bring specific player to bidding table\n"
        "• `/start_unsold_set` - Re-auction all unsold players\n"
        "• `/sold <id or name> <price> <team>` - Directly assign a player to a team\n"
        "• `/edit_team` - Edit any team (remove players or add players)\n"
        "• `/unsold <id or name>` - Remove player from a team & mark unsold (refunds purse)\n"
        "• `/pause_auction` & `/resume_auction` - Pause or resume live auction\n"
        "• `/end_auction` - Save final teams & auction data to database\n\n"
        "📊 *Scorer / Super Admin Commands:*\n"
        "• `/add_scorer` & `/remove_scorer` - Authorize/revoke scorer (Bot Owner only)\n"
        "• `/add_points <id/name> <pts>` - Add latest match points to player\n"
        "• `/set_points <id/name> <pts>` - Overwrite total points of player"
    )
    await update.message.reply_text(help_text, parse_mode=ParseMode.MARKDOWN)

async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    if update.effective_chat.type in ["group", "supergroup"]:
        if not await is_group_admin_or_creator(update, context):
            await update.message.reply_text("❌ Only Group Admins or the Bot Creator can use /start in a group.")
            return

    if chat_id in live_auctions:
        ongoing = live_auctions[chat_id]
        await update.message.reply_text(
            f"⚠️ *An auction (`{ongoing.auction_id}`) is already in progress in this chat!*\n"
            f"A new auction cannot be started until the current Auctioneer or a Group Admin ends it using `/end_auction`.",
            parse_mode=ParseMode.MARKDOWN
        )
        return

    welcome_text = (
        "Welcome to the mock auction bot, now you can make a team from scratch with friends\n"
        "After performance in real IPL/WPL, your team players will get points, make the best possible team "
        "with purse limits and other conditions to show your cricket knowledge to your friends.\n\n"
        "Choose one -"
    )
    keyboard = [
        [
            InlineKeyboardButton("◦ Mock IPL Auction", callback_data="setup_league_IPL"),
            InlineKeyboardButton("◦ Mock WPL Auction", callback_data="setup_league_WPL"),
        ]
    ]
    await update.message.reply_text(welcome_text, reply_markup=InlineKeyboardMarkup(keyboard))

# ==============================================================================
# AUCTIONEER SETUP & OWNER MANAGEMENT
# ==============================================================================
def extract_target_user(update: Update, context: ContextTypes.DEFAULT_TYPE) -> Optional[Tuple[int, str]]:
    if update.message and update.message.reply_to_message:
        u = update.message.reply_to_message.from_user
        raw_name = f"@{u.username}" if u.username else u.full_name
        return u.id, escape_md(raw_name)
    if context.args:
        for arg in context.args:
            clean = arg.strip()
            if clean.isdigit():
                return int(clean), escape_md(f"User_{clean}")
    return None

async def change_auctioneer_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    auction = live_auctions.get(chat_id)
    if not auction:
        await update.message.reply_text("❌ There is no active auction in this chat.")
        return

    is_admin = await is_group_admin_or_creator(update, context)
    if update.effective_user.id != auction.auctioneer_id and not is_admin:
        await update.message.reply_text("❌ Only the current Auctioneer or a Group Admin can change the Auctioneer.")
        return

    target = extract_target_user(update, context)
    if target:
        auction.auctioneer_id, auction.auctioneer_name = target
        await update.message.reply_text(
            f"🔨 *Auctioneer Changed!*\n*{auction.auctioneer_name}* is now the new Auctioneer for Auction `{auction.auction_id}`.",
            parse_mode=ParseMode.MARKDOWN
        )
    else:
        auction.auctioneer_id = None
        auction.auctioneer_name = ""
        btn = [[InlineKeyboardButton("🔨 Become Auctioneer", callback_data="become_auctioneer")]]
        await update.message.reply_text(
            "🔨 *The Auctioneer seat is now open!*\nClick the button below to become the new Auctioneer:",
            reply_markup=InlineKeyboardMarkup(btn),
            parse_mode=ParseMode.MARKDOWN
        )

async def set_conditions_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    auction = live_auctions.get(chat_id)
    if not auction or auction.auctioneer_id != update.effective_user.id:
        await update.message.reply_text("❌ Only the active Auctioneer can set conditions.")
        return

    if len(context.args) == 4:
        try:
            auction.purse_limit = float(context.args[0])
            auction.max_players = int(context.args[1])
            auction.min_players = int(context.args[2])
            auction.max_foreign = int(context.args[3])
        except ValueError:
            await update.message.reply_text("❌ Format: `/set_conditions <purse> <max_player> <min_player> <max_foreign>`", parse_mode=ParseMode.MARKDOWN)
            return
    else:
        auction.purse_limit, auction.max_players, auction.min_players, auction.max_foreign = 120.0, 15, 11, 6

    for t in auction.teams.values():
        t["purse"] = auction.purse_limit

    await update.message.reply_text(
        f"✅ *Auction Conditions Updated!*\n"
        f"💰 Purse: {auction.purse_limit} Cr\n"
        f"👥 Squad Size: Min {auction.min_players} | Max {auction.max_players}\n"
        f"✈️ Max Foreigners: {auction.max_foreign}\n"
        f"🧤 Mandatory: At least 1 Wicketkeeper in squad & Playing 11",
        parse_mode=ParseMode.MARKDOWN
    )

async def add_owner_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    auction = live_auctions.get(chat_id)
    if not auction or auction.auctioneer_id != update.effective_user.id:
        await update.message.reply_text("❌ Only the Auctioneer can add owners.")
        return

    target = extract_target_user(update, context)
    if not target:
        await update.message.reply_text("❌ Reply to a user or provide their UserID/username: `/add_owner @username`", parse_mode=ParseMode.MARKDOWN)
        return

    if not auction.available_teams:
        await update.message.reply_text("❌ All teams have already been assigned!")
        return

    auction.pending_owner = target
    buttons, row = [], []
    for t_name in auction.available_teams:
        row.append(InlineKeyboardButton(t_name, callback_data=f"assign_team_{t_name}"))
        if len(row) == 3:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)

    await update.message.reply_text(
        f"Select a team to assign to *{target[1]}*:",
        reply_markup=InlineKeyboardMarkup(buttons),
        parse_mode=ParseMode.MARKDOWN
    )

async def remove_owner_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    auction = live_auctions.get(chat_id)
    if not auction or auction.auctioneer_id != update.effective_user.id:
        await update.message.reply_text("❌ Only the Auctioneer can remove owners.")
        return
    if not auction.teams:
        await update.message.reply_text("❌ No teams added yet.")
        return

    buttons = [[InlineKeyboardButton(f"❌ {t} ({unescape_md(info['owner_name'])})", callback_data=f"rm_owner_{t}")]
               for t, info in auction.teams.items()]
    await update.message.reply_text("Select the team owner to remove (their bought players will move to Unsold):", reply_markup=InlineKeyboardMarkup(buttons))

async def replace_owner_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    user_id = update.effective_user.id
    auction = live_auctions.get(chat_id)

    # Check if an auction_id was explicitly passed for a completed/saved auction
    arg_auc_id = None
    if context.args:
        first_arg = context.args[0].strip().upper()
        if first_arg.startswith("AUC-"):
            arg_auc_id = first_arg

    target = extract_target_user(update, context)

    if arg_auc_id or not auction:
        conn = get_db_connection()
        if arg_auc_id:
            auc_row = conn.execute("SELECT * FROM auctions WHERE auction_id = ?", (arg_auc_id,)).fetchone()
        else:
            auc_row = conn.execute(
                "SELECT * FROM auctions WHERE chat_id = ? ORDER BY auction_id DESC LIMIT 1",
                (chat_id,)
            ).fetchone()
        if not auc_row:
            conn.close()
            await update.message.reply_text(
                "❌ Auction not found. Usage: `/replace_owner <auction_id>` (reply to new user or pass numeric user_id).",
                parse_mode=ParseMode.MARKDOWN
            )
            return
        if auc_row["auctioneer_id"] != user_id and user_id != SUPER_ADMIN_ID:
            conn.close()
            await update.message.reply_text("❌ Only the Auctioneer can replace owners.")
            return
        if not target:
            conn.close()
            await update.message.reply_text(
                "❌ Reply to the new user's message or pass their numeric User ID: `/replace_owner <auction_id> <user_id>`",
                parse_mode=ParseMode.MARKDOWN
            )
            return
        teams_rows = conn.execute(
            "SELECT * FROM auction_teams WHERE auction_id = ? ORDER BY team_name ASC",
            (auc_row["auction_id"],)
        ).fetchall()
        conn.close()
        if not teams_rows:
            await update.message.reply_text(f"❌ No saved teams found in `{auc_row['auction_id']}`.", parse_mode=ParseMode.MARKDOWN)
            return

        pending_saved_replace[(chat_id, user_id)] = (auc_row["auction_id"], target[0], target[1])
        buttons = [
            [InlineKeyboardButton(
                f"🔄 {t['team_name']} (Current: {unescape_md(t['owner_name'])})",
                callback_data=f"rep_saved_{auc_row['auction_id']}_{t['team_name']}"
            )]
            for t in teams_rows
        ]
        await update.message.reply_text(
            f"Select which team in `{auc_row['auction_id']}` *{target[1]}* will take over:",
            reply_markup=InlineKeyboardMarkup(buttons),
            parse_mode=ParseMode.MARKDOWN
        )
        return

    if auction.auctioneer_id != user_id and user_id != SUPER_ADMIN_ID:
        await update.message.reply_text("❌ Only the Auctioneer can replace owners.")
        return

    if not target:
        await update.message.reply_text("❌ Reply to the new user's message or pass their numeric User ID: `/replace_owner <user_id>`", parse_mode=ParseMode.MARKDOWN)
        return

    auction.pending_replace_user = target
    buttons = [[InlineKeyboardButton(f"🔄 {t} (Current: {unescape_md(info['owner_name'])})", callback_data=f"rep_owner_{t}")]
               for t, info in auction.teams.items()]
    await update.message.reply_text(f"Select which team *{target[1]}* will take over:", reply_markup=InlineKeyboardMarkup(buttons), parse_mode=ParseMode.MARKDOWN)

# ==============================================================================
# AUCTION FLOW COMMANDS
# ==============================================================================
async def start_auction_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    auction = live_auctions.get(chat_id)
    if not auction or auction.auctioneer_id != update.effective_user.id:
        await update.message.reply_text("❌ Only the Auctioneer can start the auction.")
        return
    if not auction.teams:
        await update.message.reply_text("❌ Add at least 1 team owner using `/add_owner` before starting.")
        return

    max_set = max((p["set"] for p in EMBEDDED_PLAYERS if p.get("league", "IPL") == auction.league_type), default=7)
    auction.started = True
    await update.message.reply_text(
        f"🎉 *{auction.league_type} AUCTION STARTED!* 🎉\n"
        f"🆔 *Unique Auction ID:* `{auction.auction_id}`\n"
        f"_(Save this ID for setting Playing 11, viewing your team in PM, and checking rankings!)_\n\n"
        f"📋 *Registered Teams ({len(auction.teams)}):*\n" +
        "\n".join([f"• *{t}*: {info['owner_name']} ({info['purse']} Cr)" for t, info in auction.teams.items()]) +
        f"\n\n🔍 View sets using `/view_set <1-{max_set}>`\n"
        f"▶️ Auctioneer can begin a set with `/start_set <1-{max_set}>`",
        parse_mode=ParseMode.MARKDOWN
    )

async def view_set_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    user_id = update.effective_user.id
    auction = live_auctions.get(chat_id)

    if update.effective_chat.type in ["group", "supergroup"]:
        if not auction or auction.auctioneer_id != user_id:
            await update.message.reply_text("📩 Non-auctioneers can only check `/view_set <n>` in my Personal Message (DM) to avoid group spam!")
            return

    if not context.args or not context.args[0].isdigit():
        await update.message.reply_text("📌 Usage: `/view_set <set_number>` (IPL: 1-20, WPL: 1-7)", parse_mode=ParseMode.MARKDOWN)
        return

    set_no = int(context.args[0])
    league = auction.league_type if auction else "IPL"
    if len(context.args) > 1 and context.args[1].upper() in ["IPL", "WPL"]:
        league = context.args[1].upper()

    conn = get_db_connection()
    rows = conn.execute(
        "SELECT * FROM master_players WHERE set_no = ? AND league = ? ORDER BY player_id",
        (set_no, league)
    ).fetchall()
    conn.close()

    if not rows:
        max_s = 20 if league == "IPL" else 7
        await update.message.reply_text(f"❌ No players found in {league} Set {set_no}. Available Sets: 1 to {max_s}.")
        return

    set_title = rows[0]["set_name"]
    lines = [f"✨ *{league} SET {set_no}: {set_title.upper()}* ✨", "━━━━━━━━━━━━━━━━━━━━"]
    for idx, r in enumerate(rows, 1):
        flag = "✈️" if r["nationality"].lower() == "foreigner" else "🇮🇳"
        role_icon = {"Batter": "🏏", "Bowler": "🎯", "Allrounder": "⚡", "Wicketkeeper": "🧤"}.get(r["role"], "🏏")
        lines.append(f"`#{r['player_id']:03d}` | {flag} *{escape_md(r['name'])}* ({role_icon} {r['role']}) — *{r['base_price']} Cr*")
    lines.append("━━━━━━━━━━━━━━━━━━━━")

    msg_text = "\n".join(lines)
    if len(msg_text) <= 4000:
        await update.message.reply_text(msg_text, parse_mode=ParseMode.MARKDOWN)
    else:
        chunk, curr_len = [], 0
        for line in lines:
            if curr_len + len(line) > 3800:
                await update.message.reply_text("\n".join(chunk), parse_mode=ParseMode.MARKDOWN)
                chunk, curr_len = [line], len(line)
            else:
                chunk.append(line)
                curr_len += len(line) + 1
        if chunk:
            await update.message.reply_text("\n".join(chunk), parse_mode=ParseMode.MARKDOWN)

def build_bidding_keyboard(has_bid: bool) -> Optional[InlineKeyboardMarkup]:
    # Button-based bidding replaced by /bid <amount> command
    return None

def format_player_caption(auction: LiveAuction, time_left: int) -> str:
    p = auction.active_player
    flag = "✈️ Foreigner" if p["nationality"].lower() == "foreigner" else "🇮🇳 India"
    status_line = (
        f"💰 *Current Bid:* {auction.current_bid:.1f} Cr ({auction.current_bidder_team})"
        if auction.current_bidder_team
        else f"🏷 *Awaiting Opening Bid at Base Price ({p['base_price']} Cr)*"
    )
    return (
        f"🔥 *LIVE {auction.league_type} AUCTION — SET {p['set_no']}* 🔥\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"🆔 *Player ID:* `#{p['player_id']}`\n"
        f"👤 *Name:* *{escape_md(p['name'])}*\n"
        f"🎭 *Role:* {p['role']}\n"
        f"🌍 *Nationality:* {flag}\n"
        f"💵 *Base Price:* {p['base_price']} Cr\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"{status_line}\n"
        f"⏳ *Time Remaining:* `{time_left} seconds`\n"
        f"💬 _Bid using `/bid <amount>` (Min +0.5 Cr, Max +5.0 Cr, step 0.5 Cr)_"
    )

async def countdown_timer(context: ContextTypes.DEFAULT_TYPE, auction: LiveAuction):
    chat_id = auction.chat_id
    p = auction.active_player
    try:
        for remaining in range(19, -1, -1):
            await asyncio.sleep(1)
            while auction.paused:
                await asyncio.sleep(1)
            if remaining in (10, 5):
                try:
                    await context.bot.edit_message_text(
                        chat_id=chat_id,
                        message_id=auction.active_msg_id,
                        text=format_player_caption(auction, remaining),
                        reply_markup=build_bidding_keyboard(auction.current_bidder_team is not None),
                        parse_mode=ParseMode.MARKDOWN
                    )
                except Exception:
                    pass

        # Time is up -> Sold or Unsold
        if auction.current_bidder_team:
            team = auction.current_bidder_team
            price = auction.current_bid
            auction.teams[team]["purse"] = round(auction.teams[team]["purse"] - price, 2)
            bought_info = dict(p)
            bought_info["sold_price"] = price
            auction.teams[team]["squad"].append(bought_info)
            auction.sold_player_ids.add(p["player_id"])
            if p["player_id"] in auction.unsold_player_ids:
                auction.unsold_player_ids.remove(p["player_id"])

            result_caption = (
                f"🔨 *SOLD!* 🔨\n"
                f"━━━━━━━━━━━━━━━━━━━━\n"
                f"👤 *{escape_md(p['name'])}* (`#{p['player_id']}`)\n"
                f"🛡 *Bought By:* *{team}*\n"
                f"💰 *Final Price:* *{price:.1f} Cr*\n"
                f"🏦 *{team} Remaining Purse:* {auction.teams[team]['purse']:.1f} Cr"
            )
        else:
            if p["player_id"] not in auction.unsold_player_ids:
                auction.unsold_player_ids.append(p["player_id"])
            result_caption = (
                f"❌ *UNSOLD!* ❌\n"
                f"━━━━━━━━━━━━━━━━━━━━\n"
                f"👤 *{escape_md(p['name'])}* (`#{p['player_id']}`) goes unsold at base price {p['base_price']} Cr."
            )

        auction.active_player = None
        try:
            await context.bot.edit_message_text(
                chat_id=chat_id,
                message_id=auction.active_msg_id,
                text=result_caption,
                reply_markup=None,
                parse_mode=ParseMode.MARKDOWN
            )
        except Exception:
            await context.bot.send_message(chat_id=chat_id, text=result_caption, parse_mode=ParseMode.MARKDOWN)

        if auction.automode and auction.current_queue and not auction.paused:
            await context.bot.send_message(chat_id=chat_id, text="⚡ *AutoMode:* Next player coming in 5 seconds...", parse_mode=ParseMode.MARKDOWN)
            await asyncio.sleep(5)
            if not auction.paused and auction.active_player is None:
                await launch_next_player(context, auction, from_timer=True)

    except asyncio.CancelledError:
        pass

async def launch_next_player(context: ContextTypes.DEFAULT_TYPE, auction: LiveAuction, custom_player: Optional[dict] = None, from_timer: bool = False):
    if not from_timer and auction.timer_task and not auction.timer_task.done():
        auction.timer_task.cancel()

    if custom_player:
        p = custom_player
    else:
        while auction.current_queue and auction.current_queue[0]["player_id"] in auction.sold_player_ids:
            auction.current_queue.pop(0)
        if not auction.current_queue:
            await context.bot.send_message(chat_id=auction.chat_id, text="✅ *Set Completed!* Use `/start_set <n>` for the next set.", parse_mode=ParseMode.MARKDOWN)
            return
        p = auction.current_queue.pop(0)

    auction.active_player = p
    auction.current_bid = p["base_price"]
    auction.current_bidder_team = None
    auction.bid_history.clear()

    msg = await context.bot.send_message(
        chat_id=auction.chat_id,
        text=format_player_caption(auction, 20),
        reply_markup=build_bidding_keyboard(False),
        parse_mode=ParseMode.MARKDOWN
    )
    auction.active_msg_id = msg.message_id
    auction.timer_task = asyncio.create_task(countdown_timer(context, auction))

async def start_set_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    auction = live_auctions.get(chat_id)
    if not auction or auction.auctioneer_id != update.effective_user.id or not auction.started:
        await update.message.reply_text("❌ Only the Auctioneer can start a set after `/start_auction`.")
        return
    if not context.args or not context.args[0].isdigit():
        await update.message.reply_text("📌 Usage: `/start_set <set_number>`", parse_mode=ParseMode.MARKDOWN)
        return

    set_no = int(context.args[0])
    conn = get_db_connection()
    rows = conn.execute(
        "SELECT * FROM master_players WHERE set_no = ? AND league = ? ORDER BY player_id",
        (set_no, auction.league_type)
    ).fetchall()
    conn.close()

    queue = [dict(r) for r in rows if r["player_id"] not in auction.sold_player_ids]
    if not queue:
        await update.message.reply_text(f"❌ No available players left in {auction.league_type} Set {set_no}.")
        return

    auction.current_set_no = set_no
    auction.current_queue = queue
    await update.message.reply_text(f"🔔 *Starting {auction.league_type} Set {set_no}: {queue[0]['set_name']}* ({len(queue)} players)", parse_mode=ParseMode.MARKDOWN)
    await launch_next_player(context, auction)

async def newplayer_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    auction = live_auctions.get(chat_id)
    if not auction or auction.auctioneer_id != update.effective_user.id:
        return
    if auction.active_player is not None:
        await update.message.reply_text("⚠️ A player is currently on the bidding table! Use `/skip_player` to skip.")
        return
    await launch_next_player(context, auction)

async def automode_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    auction = live_auctions.get(chat_id)
    if not auction or auction.auctioneer_id != update.effective_user.id:
        await update.message.reply_text("❌ Only the Auctioneer can toggle AutoMode.")
        return
    auction.automode = not auction.automode
    state = "ENABLED ✅ (5s auto-advance)" if auction.automode else "DISABLED ❌ (manual `/newplayer`)"
    await update.message.reply_text(f"⚙️ *AutoMode is now {state}*", parse_mode=ParseMode.MARKDOWN)

    if auction.automode and auction.active_player is None and auction.current_queue and not auction.paused:
        await launch_next_player(context, auction)

async def skip_player_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    auction = live_auctions.get(chat_id)
    if not auction or auction.auctioneer_id != update.effective_user.id or not auction.active_player:
        return
    skipped = auction.active_player
    if auction.timer_task:
        auction.timer_task.cancel()
    if skipped["player_id"] not in auction.unsold_player_ids:
        auction.unsold_player_ids.append(skipped["player_id"])
    auction.active_player = None
    await update.message.reply_text(f"⏭ Skipped *{escape_md(skipped['name'])}* (Moved to Unsold list).", parse_mode=ParseMode.MARKDOWN)
    if auction.automode and auction.current_queue and not auction.paused:
        await launch_next_player(context, auction)

async def bring_player_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    auction = live_auctions.get(chat_id)
    if not auction or auction.auctioneer_id != update.effective_user.id:
        return
    if not context.args:
        await update.message.reply_text("📌 Usage: `/bring_player <player_id or name>`", parse_mode=ParseMode.MARKDOWN)
        return

    query = " ".join(context.args)
    p = find_player_master(query, league=auction.league_type)
    if not p:
        p = find_player_master(query)
    if not p:
        await update.message.reply_text("❌ Player not found.")
        return
    if p["player_id"] in auction.sold_player_ids:
        await update.message.reply_text(f"❌ *{escape_md(p['name'])}* is already sold!", parse_mode=ParseMode.MARKDOWN)
        return

    auction.current_queue = [x for x in auction.current_queue if x["player_id"] != p["player_id"]]
    await launch_next_player(context, auction, custom_player=p)

async def unsold_players_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    auction = live_auctions.get(chat_id)
    if not auction or not auction.unsold_player_ids:
        await update.message.reply_text("📭 No unsold players yet.")
        return

    conn = get_db_connection()
    placeholders = ",".join("?" for _ in auction.unsold_player_ids)
    rows = conn.execute(f"SELECT * FROM master_players WHERE player_id IN ({placeholders})", auction.unsold_player_ids).fetchall()
    conn.close()

    lines = [f"📋 *UNSOLD PLAYERS LIST ({len(rows)})* 📋", "━━━━━━━━━━━━━━━━━━━━"]
    for r in rows:
        lines.append(f"• `#{r['player_id']}` *{escape_md(r['name'])}* ({r['role']}) — Base: {r['base_price']} Cr")

    chunk, curr_len = [], 0
    for line in lines:
        if curr_len + len(line) > 3800:
            await update.message.reply_text("\n".join(chunk), parse_mode=ParseMode.MARKDOWN)
            chunk, curr_len = [line], len(line)
        else:
            chunk.append(line)
            curr_len += len(line) + 1
    if chunk:
        await update.message.reply_text("\n".join(chunk), parse_mode=ParseMode.MARKDOWN)

async def start_unsold_set_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    auction = live_auctions.get(chat_id)
    if not auction or auction.auctioneer_id != update.effective_user.id:
        return
    if not auction.unsold_player_ids:
        await update.message.reply_text("❌ No players in the Unsold list to re-auction.")
        return

    conn = get_db_connection()
    placeholders = ",".join("?" for _ in auction.unsold_player_ids)
    rows = conn.execute(f"SELECT * FROM master_players WHERE player_id IN ({placeholders})", auction.unsold_player_ids).fetchall()
    conn.close()

    auction.current_queue = [dict(r) for r in rows]
    auction.unsold_player_ids.clear()
    await update.message.reply_text(f"♻️ *Starting Re-Auction of Unsold Set ({len(auction.current_queue)} players)!*", parse_mode=ParseMode.MARKDOWN)
    await launch_next_player(context, auction)

async def unsold_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    auction = live_auctions.get(chat_id)
    if not auction or auction.auctioneer_id != update.effective_user.id:
        return
    if not context.args:
        await update.message.reply_text("📌 Usage: `/unsold <player_id or name>`", parse_mode=ParseMode.MARKDOWN)
        return

    p = find_player_master(" ".join(context.args), league=auction.league_type) or find_player_master(" ".join(context.args))
    if not p:
        await update.message.reply_text("❌ Player not found.")
        return

    pid = p["player_id"]
    removed_from = None
    refund = 0.0
    for t_name, info in auction.teams.items():
        for bought in info["squad"]:
            if bought["player_id"] == pid:
                refund = bought["sold_price"]
                info["squad"].remove(bought)
                info["purse"] = round(info["purse"] + refund, 2)
                removed_from = t_name
                break

    auction.sold_player_ids.discard(pid)
    if pid not in auction.unsold_player_ids:
        auction.unsold_player_ids.append(pid)

    if removed_from:
        await update.message.reply_text(
            f"♻️ *{escape_md(p['name'])}* removed from *{removed_from}* (Refunded {refund:.1f} Cr) and added to Unsold list.",
            parse_mode=ParseMode.MARKDOWN
        )
    else:
        await update.message.reply_text(f"♻️ *{escape_md(p['name'])}* marked as Unsold.", parse_mode=ParseMode.MARKDOWN)

async def pause_auction_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    auction = live_auctions.get(update.effective_chat.id)
    if auction and auction.auctioneer_id == update.effective_user.id:
        auction.paused = True
        await update.message.reply_text("⏸ *Auction Paused!* Use `/resume_auction` to continue.", parse_mode=ParseMode.MARKDOWN)

async def resume_auction_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    auction = live_auctions.get(update.effective_chat.id)
    if auction and auction.auctioneer_id == update.effective_user.id:
        auction.paused = False
        await update.message.reply_text("▶️ *Auction Resumed!*", parse_mode=ParseMode.MARKDOWN)
        if auction.automode and auction.active_player is None and auction.current_queue:
            await launch_next_player(context, auction)

async def end_auction_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    auction = live_auctions.get(chat_id)
    if not auction:
        await update.message.reply_text("❌ There is no ongoing auction in this chat.")
        return

    is_admin = await is_group_admin_or_creator(update, context)
    if update.effective_user.id != auction.auctioneer_id and not is_admin:
        await update.message.reply_text("❌ Only the Auctioneer or a Group Admin can end the auction using `/end_auction`.", parse_mode=ParseMode.MARKDOWN)
        return

    if auction.timer_task:
        auction.timer_task.cancel()

    conn = get_db_connection()
    c = conn.cursor()
    c.execute("""
        INSERT OR REPLACE INTO auctions
        (auction_id, chat_id, league_type, auctioneer_id, purse_limit, max_players, min_players, max_foreign, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'COMPLETED')
    """, (auction.auction_id, chat_id, auction.league_type, auction.auctioneer_id,
          auction.purse_limit, auction.max_players, auction.min_players, auction.max_foreign))

    for t_name, info in auction.teams.items():
        c.execute("""
            INSERT OR REPLACE INTO auction_teams (auction_id, team_name, owner_id, owner_name, remaining_purse)
            VALUES (?, ?, ?, ?, ?)
        """, (auction.auction_id, t_name, info["owner_id"], info["owner_name"], info["purse"]))
        for sp in info["squad"]:
            c.execute("""
                INSERT OR REPLACE INTO auction_purchases (auction_id, player_id, team_name, sold_price)
                VALUES (?, ?, ?, ?)
            """, (auction.auction_id, sp["player_id"], t_name, sp["sold_price"]))

    conn.commit()
    conn.close()

    live_auctions.pop(chat_id, None)

    await update.message.reply_text(
        f"🏁 *AUCTION ENDED & SAVED!* 🏁\n"
        f"🆔 *Auction ID:* `{auction.auction_id}`\n\n"
        f"👉 All team owners can now select their Playing 11 & Impact Players interactively using:\n"
        f"`/set11 {auction.auction_id}` (or simply `/set11`)\n\n"
        f"📋 Check your saved team & live points anytime in PM with `/myteamlist {auction.auction_id}`\n"
        f"🏆 Check live rankings anytime with `/ranking {auction.auction_id}`",
        parse_mode=ParseMode.MARKDOWN
    )

# ==============================================================================

# ==============================================================================
# /BID, /SOLD, /EDIT_TEAM, /TRADE COMMANDS
# ==============================================================================
async def bid_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    user = update.effective_user
    auction = live_auctions.get(chat_id)
    if not auction:
        await update.message.reply_text("❌ No active auction in this chat.")
        return
    if auction.paused:
        await update.message.reply_text("⏸ Auction is currently paused!")
        return
    p = auction.active_player
    if not p:
        await update.message.reply_text("❌ No active player on the bidding table!")
        return

    team_name = get_user_team(auction, user.id)
    if not team_name:
        await update.message.reply_text("❌ Only registered Team Owners can bid!")
        return

    if not context.args:
        await update.message.reply_text("📌 Usage: `/bid <amount>` (e.g., `/bid 4.5`)", parse_mode=ParseMode.MARKDOWN)
        return

    try:
        new_bid = round(float(context.args[0]), 2)
    except ValueError:
        await update.message.reply_text("❌ Bid amount must be a number (e.g., `/bid 4.5`).", parse_mode=ParseMode.MARKDOWN)
        return

    # Must be a multiple of 0.5
    if abs(round(new_bid * 2) - new_bid * 2) > 1e-6:
        await update.message.reply_text("❌ Bid amount must be in multiples of `0.5` Cr (e.g., 2.0, 2.5, 3.0).", parse_mode=ParseMode.MARKDOWN)
        return

    base = float(p["base_price"])
    if auction.current_bidder_team is None:
        # First bid can be base price OR base + 0.5..5.0
        if new_bid < base:
            await update.message.reply_text(f"❌ Opening bid must be at least base price `{base:.1f} Cr`.", parse_mode=ParseMode.MARKDOWN)
            return
        inc = round(new_bid - base, 2)
        if inc > 5.0:
            await update.message.reply_text(f"❌ Maximum increment allowed is `+5.0 Cr` (max opening bid: `{base + 5.0:.1f} Cr`).", parse_mode=ParseMode.MARKDOWN)
            return
    else:
        if auction.current_bidder_team == team_name:
            await update.message.reply_text("⚠️ You already hold the highest bid!")
            return
        inc = round(new_bid - auction.current_bid, 2)
        if inc < 0.5:
            await update.message.reply_text(f"❌ Minimum increment is `+0.5 Cr`! Bid at least `{auction.current_bid + 0.5:.1f} Cr`.", parse_mode=ParseMode.MARKDOWN)
            return
        if inc > 5.0:
            await update.message.reply_text(f"❌ Maximum increment is `+5.0 Cr` at a time! Max allowed: `{auction.current_bid + 5.0:.1f} Cr`.", parse_mode=ParseMode.MARKDOWN)
            return

    t_info = auction.teams[team_name]
    current_squad_size = len(t_info["squad"])
    if current_squad_size >= auction.max_players:
        await update.message.reply_text(f"❌ Squad full ({auction.max_players}/{auction.max_players})!")
        return
    if new_bid > t_info["purse"]:
        await update.message.reply_text(f"❌ Insufficient purse! You have `{t_info['purse']:.1f} Cr`.", parse_mode=ParseMode.MARKDOWN)
        return

    remaining_mandatory_after_this = max(0, auction.min_players - (current_squad_size + 1))
    required_reserve = round(remaining_mandatory_after_this * 0.5, 2)
    max_allowed_bid = round(t_info["purse"] - required_reserve, 2)
    if new_bid > max_allowed_bid:
        await update.message.reply_text(
            f"❌ Max bid allowed is `{max_allowed_bid:.1f} Cr`! You must reserve `{required_reserve:.1f} Cr` to fill your minimum squad of {auction.min_players}.",
            parse_mode=ParseMode.MARKDOWN
        )
        return

    if p["nationality"].lower() == "foreigner":
        f_cnt = sum(1 for x in t_info["squad"] if x["nationality"].lower() == "foreigner")
        if f_cnt >= auction.max_foreign:
            await update.message.reply_text(f"❌ Max Foreigner limit ({auction.max_foreign}) reached!")
            return

    has_wk = any(x["role"].lower() == "wicketkeeper" for x in t_info["squad"])
    if not has_wk and current_squad_size == auction.max_players - 1 and p["role"].lower() != "wicketkeeper":
        await update.message.reply_text("❌ Your last squad slot is reserved for a mandatory Wicketkeeper!")
        return

    auction.current_bid = new_bid
    auction.current_bidder_team = team_name
    auction.bid_history.append((team_name, new_bid, time.time()))

    if auction.timer_task:
        auction.timer_task.cancel()
    auction.timer_task = asyncio.create_task(countdown_timer(context, auction))

    try:
        await context.bot.edit_message_text(
            chat_id=chat_id,
            message_id=auction.active_msg_id,
            text=format_player_caption(auction, 20),
            reply_markup=None,
            parse_mode=ParseMode.MARKDOWN
        )
    except Exception:
        pass
    await update.message.reply_text(f"✅ Bid placed: *{new_bid:.1f} Cr* by *{team_name}* (Timer reset to 20s)", parse_mode=ParseMode.MARKDOWN)


async def sold_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    auction = live_auctions.get(chat_id)
    if not auction or auction.auctioneer_id != update.effective_user.id:
        await update.message.reply_text("❌ Only the active Auctioneer can use `/sold`.", parse_mode=ParseMode.MARKDOWN)
        return
    if len(context.args) < 3:
        await update.message.reply_text("📌 Usage: `/sold <player_name_or_id> <price> <team_name>`", parse_mode=ParseMode.MARKDOWN)
        return

    team_arg = context.args[-1].upper()
    matched_team = next((t for t in auction.teams if t.upper() == team_arg), None)
    if not matched_team:
        await update.message.reply_text(f"❌ Team `{team_arg}` not found in this auction.", parse_mode=ParseMode.MARKDOWN)
        return

    try:
        price = round(float(context.args[-2]), 2)
    except ValueError:
        await update.message.reply_text("❌ Price must be a valid number.", parse_mode=ParseMode.MARKDOWN)
        return

    p_query = " ".join(context.args[:-2])
    p = find_player_master(p_query, league=auction.league_type) or find_player_master(p_query)
    if not p:
        await update.message.reply_text("❌ Player not found.")
        return

    pid = p["player_id"]
    if pid in auction.sold_player_ids:
        await update.message.reply_text(f"❌ *{escape_md(p['name'])}* is already sold!", parse_mode=ParseMode.MARKDOWN)
        return

    t_info = auction.teams[matched_team]
    if price > t_info["purse"]:
        await update.message.reply_text(f"❌ Insufficient purse for *{matched_team}* (`{t_info['purse']:.1f} Cr` left).", parse_mode=ParseMode.MARKDOWN)
        return

    bought = dict(p)
    bought["sold_price"] = price
    t_info["squad"].append(bought)
    t_info["purse"] = round(t_info["purse"] - price, 2)
    auction.sold_player_ids.add(pid)
    if pid in auction.unsold_player_ids:
        auction.unsold_player_ids.remove(pid)
    if auction.active_player and auction.active_player["player_id"] == pid:
        if auction.timer_task:
            auction.timer_task.cancel()
        auction.active_player = None

    await update.message.reply_text(
        f"✅ *SOLD DIRECTLY!*\n👤 *{escape_md(p['name'])}* (`#{pid}`)\n🛡 *Team:* *{matched_team}*\n💰 *Price:* *{price:.1f} Cr*\n🏦 *Remaining Purse:* {t_info['purse']:.1f} Cr",
        parse_mode=ParseMode.MARKDOWN
    )


async def edit_team_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    auction = live_auctions.get(chat_id)
    if not auction or auction.auctioneer_id != update.effective_user.id:
        await update.message.reply_text("❌ Only the active Auctioneer can use `/edit_team`.", parse_mode=ParseMode.MARKDOWN)
        return
    if not auction.teams:
        await update.message.reply_text("❌ No teams registered yet.")
        return

    buttons, row = [], []
    for t_name in auction.teams.keys():
        row.append(InlineKeyboardButton(f"🛡 {t_name}", callback_data=f"edteam_sel_{t_name}"))
        if len(row) == 3:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)

    await update.message.reply_text(
        "🛠 *Select a team to edit:*",
        reply_markup=InlineKeyboardMarkup(buttons),
        parse_mode=ParseMode.MARKDOWN
    )


def render_edit_team_menu(auction: LiveAuction, team_name: str) -> Tuple[str, InlineKeyboardMarkup]:
    info = auction.teams[team_name]
    squad = info["squad"]
    text = (
        f"🛠 *EDIT TEAM: {team_name}* (Purse: `{info['purse']:.1f} Cr` | Squad: `{len(squad)}/{auction.max_players}`)\n"
        f"_Click ❌ to remove a player, or add a new player below:_"
    )
    buttons = []
    for p in squad:
        buttons.append([
            InlineKeyboardButton(
                f"{p['name']} ({p['sold_price']:.1f} Cr) ❌",
                callback_data=f"edteam_rm_{team_name}_{p['player_id']}"
            )
        ])
    buttons.append([InlineKeyboardButton("➕ Add Players", callback_data=f"edteam_add_{team_name}")])
    buttons.append([InlineKeyboardButton("⬅️ Back to Teams", callback_data="edteam_back")])
    return text, InlineKeyboardMarkup(buttons)


async def edit_team_add_text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    auction = live_auctions.get(chat_id)
    if not auction or not auction.pending_edit_team:
        return
    if update.effective_user.id != auction.auctioneer_id:
        return

    txt = (update.message.text or "").strip()
    if not txt or txt.startswith("/"):
        return

    parts = txt.split()
    if len(parts) < 2:
        await update.message.reply_text("📌 Reply format: `<player_id_or_name> <price>` (e.g., `18 12.5`)", parse_mode=ParseMode.MARKDOWN)
        return

    try:
        price = round(float(parts[-1]), 2)
    except ValueError:
        await update.message.reply_text("❌ Last value must be the price (e.g., `Virat Kohli 12.5`).", parse_mode=ParseMode.MARKDOWN)
        return

    team_name = auction.pending_edit_team
    p_query = " ".join(parts[:-1])
    p = find_player_master(p_query, league=auction.league_type) or find_player_master(p_query)
    if not p:
        await update.message.reply_text("❌ Player not found.")
        return

    pid = p["player_id"]
    if pid in auction.sold_player_ids:
        await update.message.reply_text(f"❌ *{escape_md(p['name'])}* is already in a team!", parse_mode=ParseMode.MARKDOWN)
        return

    t_info = auction.teams[team_name]
    if price > t_info["purse"]:
        await update.message.reply_text(f"❌ Insufficient purse for *{team_name}* (`{t_info['purse']:.1f} Cr`).", parse_mode=ParseMode.MARKDOWN)
        return

    bought = dict(p)
    bought["sold_price"] = price
    t_info["squad"].append(bought)
    t_info["purse"] = round(t_info["purse"] - price, 2)
    auction.sold_player_ids.add(pid)
    if pid in auction.unsold_player_ids:
        auction.unsold_player_ids.remove(pid)

    auction.pending_edit_team = None
    await update.message.reply_text(
        f"✅ Added *{escape_md(p['name'])}* (`#{pid}`) to *{team_name}* for *{price:.1f} Cr*.\nRemaining purse: `{t_info['purse']:.1f} Cr`",
        parse_mode=ParseMode.MARKDOWN
    )



async def trade_toggle_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    user_id = update.effective_user.id

    auction_id = None
    mode = None
    for a in (context.args or []):
        au = a.strip().upper()
        if au.startswith("AUC-"):
            auction_id = au
        elif au in ("ON", "OFF"):
            mode = au

    conn = get_db_connection()
    if auction_id:
        auc_row = conn.execute("SELECT * FROM auctions WHERE auction_id = ?", (auction_id,)).fetchone()
    else:
        auc_row = conn.execute(
            "SELECT * FROM auctions WHERE chat_id = ? ORDER BY auction_id DESC LIMIT 1",
            (chat_id,)
        ).fetchone()
    conn.close()

    if not auc_row:
        await update.message.reply_text("❌ No saved auction found. Usage: `/trade_toggle <auction_id> on|off`", parse_mode=ParseMode.MARKDOWN)
        return

    if auc_row["auctioneer_id"] != user_id and user_id != SUPER_ADMIN_ID:
        await update.message.reply_text("❌ Only the Auctioneer can toggle post-auction trading.")
        return

    curr = bool(auc_row["post_trade_enabled"]) if "post_trade_enabled" in auc_row.keys() else False
    if mode == "ON":
        new_state = True
    elif mode == "OFF":
        new_state = False
    else:
        new_state = not curr

    _set_post_trade_enabled(auc_row["auction_id"], new_state)
    status_txt = "ENABLED ✅" if new_state else "DISABLED ❌"
    await update.message.reply_text(
        f"🔁 Post-auction trading for `{auc_row['auction_id']}` is now *{status_txt}*.",
        parse_mode=ParseMode.MARKDOWN
    )

async def trade_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    user = update.effective_user
    auction = live_auctions.get(chat_id)

    # Check if post-auction trade is requested with <auction_id>
    args = list(context.args or [])
    req_auc_id = None
    if args and args[0].strip().upper().startswith("AUC-"):
        req_auc_id = args.pop(0).strip().upper()

    if req_auc_id or not auction:
        conn = get_db_connection()
        if req_auc_id:
            auc_row = conn.execute("SELECT * FROM auctions WHERE auction_id = ?", (req_auc_id,)).fetchone()
        else:
            auc_row = conn.execute(
                "SELECT * FROM auctions WHERE chat_id = ? ORDER BY auction_id DESC LIMIT 1",
                (chat_id,)
            ).fetchone()
        if not auc_row:
            conn.close()
            await update.message.reply_text("❌ No active or saved auction found. Usage: `/trade <auction_id> <player_name_or_id>`", parse_mode=ParseMode.MARKDOWN)
            return
        enabled = bool(auc_row["post_trade_enabled"]) if "post_trade_enabled" in auc_row.keys() else False
        if not enabled:
            conn.close()
            await update.message.reply_text(
                f"❌ Post-auction trading is currently *DISABLED* for `{auc_row['auction_id']}`. Ask the Auctioneer to run `/trade_toggle {auc_row['auction_id']} on`.",
                parse_mode=ParseMode.MARKDOWN
            )
            return
        seller_row = conn.execute(
            "SELECT * FROM auction_teams WHERE auction_id = ? AND owner_id = ?",
            (auc_row["auction_id"], user.id)
        ).fetchone()
        if not seller_row:
            conn.close()
            await update.message.reply_text(f"❌ You do not own a team in `{auc_row['auction_id']}`.", parse_mode=ParseMode.MARKDOWN)
            return
        if not args:
            conn.close()
            await update.message.reply_text("📌 Usage: `/trade <auction_id> <player_name_or_id>`", parse_mode=ParseMode.MARKDOWN)
            return
        query = " ".join(args).strip().lstrip("#").lower()
        rows = conn.execute("""
            SELECT m.player_id, m.name, ap.sold_price
            FROM auction_purchases ap
            JOIN master_players m ON ap.player_id = m.player_id
            WHERE ap.auction_id = ? AND ap.team_name = ?
        """, (auc_row["auction_id"], seller_row["team_name"])).fetchall()
        conn.close()
        target_player = None
        for r in rows:
            if (query.isdigit() and int(r["player_id"]) == int(query)) or query in str(r["name"]).lower():
                target_player = {"player_id": r["player_id"], "name": r["name"], "sold_price": float(r["sold_price"])}
                break
        if not target_player:
            await update.message.reply_text(f"❌ That player is not in your team (*{seller_row['team_name']}*).", parse_mode=ParseMode.MARKDOWN)
            return

        trade_id = "POST-" + uuid.uuid4().hex[:7].upper()
        post_trades[trade_id] = {
            "auction_id": auc_row["auction_id"],
            "seller_team": seller_row["team_name"],
            "seller_id": user.id,
            "seller_player": target_player,
            "buyer_team": None,
            "buyer_id": None,
            "buyer_player": None,
        }
        kb = InlineKeyboardMarkup([[InlineKeyboardButton("➕ Add in my team", callback_data=f"ptrd_take_{trade_id}")]])
        await update.message.reply_text(
            f"🔁 *POST-AUCTION TRADE AVAILABLE!* (`{auc_row['auction_id']}`)\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"👤 *Player:* *{escape_md(target_player['name'])}* (`#{target_player['player_id']}`)\n"
            f"🛡 *From Team:* *{seller_row['team_name']}*\n"
            f"💰 *Auction Price:* *{target_player['sold_price']:.1f} Cr*\n\n"
            f"_Tap below to offer a player from your team in exchange:_",
            reply_markup=kb,
            parse_mode=ParseMode.MARKDOWN
        )
        return

    seller_team = get_user_team(auction, user.id)
    if not seller_team:
        await update.message.reply_text("❌ Only registered Team Owners can trade players.")
        return

    if not args:
        await update.message.reply_text("📌 Usage: `/trade <player_name_or_id>`", parse_mode=ParseMode.MARKDOWN)
        return

    query = " ".join(args).strip().lstrip("#").lower()
    seller_squad = auction.teams[seller_team]["squad"]
    target_player = None
    for sp in seller_squad:
        if (query.isdigit() and sp["player_id"] == int(query)) or query in sp["name"].lower():
            target_player = sp
            break

    if not target_player:
        await update.message.reply_text(f"❌ That player is not in your team (*{seller_team}*).", parse_mode=ParseMode.MARKDOWN)
        return

    trade_id = uuid.uuid4().hex[:8].upper()
    auction.pending_trades[trade_id] = {
        "seller_team": seller_team,
        "seller_id": user.id,
        "seller_player": target_player,
        "buyer_team": None,
        "buyer_id": None,
        "buyer_player": None,
    }

    kb = InlineKeyboardMarkup([[InlineKeyboardButton("➕ Add in my team", callback_data=f"trd_take_{trade_id}")]])
    await update.message.reply_text(
        f"🔁 *PLAYER AVAILABLE FOR TRADE!*\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"👤 *Player:* *{escape_md(target_player['name'])}* (`#{target_player['player_id']}`)\n"
        f"🛡 *From Team:* *{seller_team}*\n"
        f"💰 *Auction Price:* *{target_player['sold_price']:.1f} Cr*\n\n"
        f"_Tap below to offer a player from your team in exchange (purse limit must not breach):_",
        reply_markup=kb,
        parse_mode=ParseMode.MARKDOWN
    )

# ==============================================================================
# TEAM & PURSE INSPECTION COMMANDS (LIVE + HISTORICAL SAVED AUCTIONS)
# ==============================================================================
async def purse_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    auction = live_auctions.get(update.effective_chat.id)
    if not auction or not auction.teams:
        await update.message.reply_text("❌ No active auction teams in this chat.")
        return

    lines = ["💰 *Purse details for all teams:*", ""]
    for t_name, info in auction.teams.items():
        lines.append(f"*{t_name}* - {info['purse']:.1f} cr left (squad {len(info['squad'])}/{auction.max_players})")
    await update.message.reply_text("\n".join(lines), parse_mode=ParseMode.MARKDOWN)

def format_live_team_details(auction: LiveAuction, team_key: str) -> str:
    info = auction.teams[team_key]
    squad = info["squad"]
    foreign_cnt = sum(1 for p in squad if p["nationality"].lower() == "foreigner")
    bat_cnt = sum(1 for p in squad if p["role"].lower() == "batter")
    bowl_cnt = sum(1 for p in squad if p["role"].lower() == "bowler")
    ar_cnt = sum(1 for p in squad if p["role"].lower() == "allrounder")
    wk_cnt = sum(1 for p in squad if p["role"].lower() == "wicketkeeper")

    # Fetch latest points from DB for live display
    conn = get_db_connection()
    pts_map = {}
    if squad:
        pids = [p["player_id"] for p in squad]
        ph = ",".join("?" for _ in pids)
        for r in conn.execute(f"SELECT player_id, points FROM master_players WHERE player_id IN ({ph})", pids).fetchall():
            pts_map[r["player_id"]] = r["points"]
    conn.close()

    header = (
        f"🛡 *TEAM: {team_key}* (`{auction.auction_id}`)\n"
        f"💰 Remaining Purse: {info['purse']:.1f} Cr\n"
        f"👥 Total Squad: {len(squad)} / {auction.max_players} (Min: {auction.min_players})\n"
        f"✈️ Foreigners: {foreign_cnt} / {auction.max_foreign}\n"
        f"📊 Roles: Bat: {bat_cnt} | Bowl: {bowl_cnt} | AR: {ar_cnt} | WK: {wk_cnt}\n\n"
        f"*Bought Players:*\n"
    )
    if not squad:
        return header + "_No players bought yet._"

    p_lines = []
    for idx, p in enumerate(squad, 1):
        fl = " ✈️" if p["nationality"].lower() == "foreigner" else ""
        pts = pts_map.get(p["player_id"], 0.0)
        p_lines.append(f"{idx}. {escape_md(p['name'])}{fl} ({p['role']}) - {p['sold_price']:.1f} Cr | *{pts:.1f} Pts*")
    return header + "\n".join(p_lines)

def format_saved_team_details(auction_id: str, team_name: str) -> Optional[str]:
    conn = get_db_connection()
    auc_row = conn.execute("SELECT * FROM auctions WHERE auction_id = ?", (auction_id,)).fetchone()
    team_row = conn.execute(
        "SELECT * FROM auction_teams WHERE auction_id = ? AND UPPER(team_name) = ?",
        (auction_id, team_name.upper())
    ).fetchone()

    if not auc_row or not team_row:
        conn.close()
        return None

    actual_team_name = team_row["team_name"]
    rows = conn.execute("""
        SELECT m.*, ap.sold_price
        FROM auction_purchases ap
        JOIN master_players m ON ap.player_id = m.player_id
        WHERE ap.auction_id = ? AND ap.team_name = ?
        ORDER BY m.player_id ASC
    """, (auction_id, actual_team_name)).fetchall()
    conn.close()

    squad = [dict(r) for r in rows]
    foreign_cnt = sum(1 for p in squad if p["nationality"].lower() == "foreigner")
    bat_cnt = sum(1 for p in squad if p["role"].lower() == "batter")
    bowl_cnt = sum(1 for p in squad if p["role"].lower() == "bowler")
    ar_cnt = sum(1 for p in squad if p["role"].lower() == "allrounder")
    wk_cnt = sum(1 for p in squad if p["role"].lower() == "wicketkeeper")

    xi_ids = json.loads(team_row["playing_11"] or "[]")
    imp_ids = json.loads(team_row["impact_players"] or "[]")
    eff_pts, _, subs_made, counting_ids = calculate_effective_team_points(xi_ids, imp_ids)

    header = (
        f"🛡 *TEAM: {actual_team_name}* (`{auction_id}` - {auc_row['league_type']})\n"
        f"👤 Owner: {team_row['owner_name']}\n"
        f"💰 Remaining Purse: {team_row['remaining_purse']:.1f} Cr\n"
        f"👥 Total Squad: {len(squad)} / {auc_row['max_players']} (Min: {auc_row['min_players']})\n"
        f"✈️ Foreigners: {foreign_cnt} / {auc_row['max_foreign']}\n"
        f"📊 Roles: Bat: {bat_cnt} | Bowl: {bowl_cnt} | AR: {ar_cnt} | WK: {wk_cnt}\n"
        f"🏆 *Effective Fantasy Points (XI + Impact): {eff_pts:.1f} Pts*\n\n"
        f"*Squad & Live Points:*\n"
    )
    if not squad:
        return header + "_No players bought in this auction._"

    p_lines = []
    for idx, p in enumerate(squad, 1):
        fl = " ✈️" if p["nationality"].lower() == "foreigner" else ""
        pid = p["player_id"]
        tag = ""
        if pid in counting_ids:
            tag = " [XI✅]"
        elif pid in imp_ids:
            tag = " [IMP]"
        elif pid in xi_ids:
            tag = " [XI-Subbed]"
        p_lines.append(
            f"{idx}. *{escape_md(p['name'])}*{fl} ({p['role']}) — {p['sold_price']:.1f} Cr | *{p['points']:.1f} Pts*{tag}"
        )

    footer = ""
    if subs_made:
        footer = "\n\n⚡ *Active Impact Substitutions:*\n" + "\n".join([f"• _{s}_" for s in subs_made])

    return header + "\n".join(p_lines) + footer

async def teamlist_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    auction = live_auctions.get(chat_id)

    if not context.args:
        await update.message.reply_text(
            "📌 Usage:\n• In active group: `/teamlist <team_name>`\n• For saved auction: `/teamlist <team_name> <auction_id>`",
            parse_mode=ParseMode.MARKDOWN
        )
        return

    target_team = context.args[0].upper()

    # If auction_id is explicitly provided as 2nd argument
    if len(context.args) >= 2:
        auction_id = context.args[1].upper()
        saved_text = format_saved_team_details(auction_id, target_team)
        if not saved_text:
            await update.message.reply_text(f"❌ Team `{target_team}` not found in Auction `{auction_id}`.", parse_mode=ParseMode.MARKDOWN)
            return
        await update.message.reply_text(saved_text, parse_mode=ParseMode.MARKDOWN)
        return

    if auction:
        matched = next((t for t in auction.teams if t.upper() == target_team), None)
        if not matched:
            await update.message.reply_text(f"❌ Team `{target_team}` not found in current auction.", parse_mode=ParseMode.MARKDOWN)
            return
        await update.message.reply_text(format_live_team_details(auction, matched), parse_mode=ParseMode.MARKDOWN)
        return

    await update.message.reply_text("📌 No live auction in this chat. Use `/teamlist <team_name> <auction_id>` for past auctions.", parse_mode=ParseMode.MARKDOWN)

async def myteamlist_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    user_id = update.effective_user.id

    # 1. If <auction_id> is provided (works in Bot PM as well as any group!)
    if context.args:
        auction_id = context.args[0].upper()

        # Check if that auction_id is currently live in any group
        live_match = next((a for a in live_auctions.values() if a.auction_id == auction_id), None)
        if live_match:
            t_name = get_user_team(live_match, user_id)
            if not t_name:
                await update.message.reply_text(f"❌ You do not own a team in live Auction `{auction_id}`.", parse_mode=ParseMode.MARKDOWN)
                return
            await update.message.reply_text(format_live_team_details(live_match, t_name), parse_mode=ParseMode.MARKDOWN)
            return

        # Otherwise fetch from saved auctions in SQLite DB
        conn = get_db_connection()
        team_row = conn.execute(
            "SELECT team_name FROM auction_teams WHERE auction_id = ? AND owner_id = ?",
            (auction_id, user_id)
        ).fetchone()
        conn.close()

        if not team_row:
            await update.message.reply_text(
                f"❌ You do not have a saved team in Auction `{auction_id}` (or the Auction ID is invalid).",
                parse_mode=ParseMode.MARKDOWN
            )
            return

        saved_text = format_saved_team_details(auction_id, team_row["team_name"])
        await update.message.reply_text(saved_text, parse_mode=ParseMode.MARKDOWN)
        return

    # 2. If no argument given in a group with a live auction -> show live team
    auction = live_auctions.get(chat_id)
    if auction:
        t_name = get_user_team(auction, user_id)
        if not t_name:
            await update.message.reply_text("❌ You do not own a team in this auction.")
            return
        await update.message.reply_text(format_live_team_details(auction, t_name), parse_mode=ParseMode.MARKDOWN)
        return

    # 3. If no argument given in Bot PM (or chat without live auction) -> list user's saved auctions or show latest
    conn = get_db_connection()
    user_auctions = conn.execute("""
        SELECT at.auction_id, at.team_name, a.league_type
        FROM auction_teams at
        JOIN auctions a ON at.auction_id = a.auction_id
        WHERE at.owner_id = ?
        ORDER BY a.auction_id DESC
    """, (user_id,)).fetchall()
    conn.close()

    if not user_auctions:
        await update.message.reply_text("❌ You haven't participated in any saved auctions yet. Use `/myteamlist <auction_id>`.")
        return

    if len(user_auctions) == 1:
        only = user_auctions[0]
        await update.message.reply_text(format_saved_team_details(only["auction_id"], only["team_name"]), parse_mode=ParseMode.MARKDOWN)
    else:
        lines = [
            "📋 *Your Past & Completed Auctions:*",
            "Send `/myteamlist <auction_id>` to view full squad & updated points for any auction:\n"
        ]
        for ua in user_auctions:
            lines.append(f"• `{ua['auction_id']}` — *{ua['team_name']}* ({ua['league_type']})")
        await update.message.reply_text("\n".join(lines), parse_mode=ParseMode.MARKDOWN)

# ==============================================================================
# INTERACTIVE /SET11 BUILDER & RANKING COMMANDS
# ==============================================================================
def render_set11_Menu(session: dict) -> Tuple[str, InlineKeyboardMarkup]:
    stage = session["stage"]
    squad = session["squad"]
    xi_ids = session["xi_ids"]
    imp_ids = session["impact_ids"]
    p_map = {p["player_id"]: p for p in squad}

    xi_players = [p_map[pid] for pid in xi_ids]
    f_cnt = sum(1 for p in xi_players if p["nationality"].lower() == "foreigner")
    wk_cnt = sum(1 for p in xi_players if p["role"].lower() == "wicketkeeper")

    role_short = {"Batter": "Bat", "Bowler": "Bowl", "Allrounder": "AR", "Wicketkeeper": "WK"}

    if stage == "XI":
        text = (
            f"🏏 *SELECT PLAYING 11 — {session['team_name']} (`{session['auction_id']}`)*\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"✅ *Selected:* `{len(xi_ids)} / 11`\n"
            f"✈️ *Foreigners:* `{f_cnt} / 4`  |  🧤 *Wicketkeepers:* `{wk_cnt}` (Min 1)\n\n"
            f"👇 _Tap player buttons below to select or deselect your main 11 players:_"
        )
        buttons, row = [], []
        for p in squad:
            pid = p["player_id"]
            is_sel = pid in xi_ids
            mark = "✅ " if is_sel else ""
            fl = "✈️" if p["nationality"].lower() == "foreigner" else ""
            r_tag = role_short.get(p["role"], p["role"])
            btn_label = f"{mark}{p['name']}{fl} ({r_tag})"
            row.append(InlineKeyboardButton(btn_label, callback_data=f"s11_xi_{pid}"))
            if len(row) == 2:
                buttons.append(row)
                row = []
        if row:
            buttons.append(row)

        if len(xi_ids) == 11:
            buttons.append([InlineKeyboardButton("➡️ Next: Choose Impact Players (Optional)", callback_data="s11_to_imp")])
            buttons.append([InlineKeyboardButton("💾 Submit Playing 11 (Without Impact)", callback_data="s11_submit")])
        return text, InlineKeyboardMarkup(buttons)

    else:
        text = (
            f"⚡ *SELECT IMPACT PLAYERS (OPTIONAL) — {session['team_name']}*\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"✅ *Playing 11 Locked:* 11 Players (✈️ {f_cnt}/4 | 🧤 WK: {wk_cnt})\n"
            f"🔄 *Impact Players Selected:* `{len(imp_ids)} / 4` (Optional)\n\n"
            f"👇 _Tap up to 4 bench players as Impact Players, or click Submit directly:_"
        )
        buttons, row = [], []
        bench = [p for p in squad if p["player_id"] not in xi_ids]
        for p in bench:
            pid = p["player_id"]
            is_sel = pid in imp_ids
            mark = "⭐ " if is_sel else ""
            fl = "✈️" if p["nationality"].lower() == "foreigner" else ""
            r_tag = role_short.get(p["role"], p["role"])
            btn_label = f"{mark}{p['name']}{fl} ({r_tag})"
            row.append(InlineKeyboardButton(btn_label, callback_data=f"s11_imp_{pid}"))
            if len(row) == 2:
                buttons.append(row)
                row = []
        if row:
            buttons.append(row)

        buttons.append([
            InlineKeyboardButton("⬅️ Back to Playing 11", callback_data="s11_back_xi"),
            InlineKeyboardButton("💾 Submit Final Team", callback_data="s11_submit")
        ])
        return text, InlineKeyboardMarkup(buttons)

async def _start_set11_session_for_team(update: Update, context: ContextTypes.DEFAULT_TYPE, chat_id: int, user_id: int, auction_id: str, team_name: str, edit_msg: bool = False):
    conn = get_db_connection()
    team_row = conn.execute(
        "SELECT * FROM auction_teams WHERE auction_id = ? AND team_name = ?",
        (auction_id, team_name)
    ).fetchone()
    if not team_row:
        conn.close()
        msg = f"❌ Team `{team_name}` not found in Auction `{auction_id}`."
        if edit_msg and update.callback_query:
            await update.callback_query.answer(msg, show_alert=True)
        else:
            await update.message.reply_text(msg, parse_mode=ParseMode.MARKDOWN)
        return

    rows = conn.execute("""
        SELECT m.* FROM master_players m
        JOIN auction_purchases ap ON m.player_id = ap.player_id
        WHERE ap.auction_id = ? AND ap.team_name = ?
        ORDER BY m.player_id ASC
    """, (auction_id, team_name)).fetchall()
    conn.close()

    squad = [dict(r) for r in rows]
    if len(squad) < 11:
        msg = f"❌ Squad (*{team_name}*) only has {len(squad)} players. At least 11 players are required!"
        if edit_msg and update.callback_query:
            await update.callback_query.answer(msg, show_alert=True)
        else:
            await update.message.reply_text(msg, parse_mode=ParseMode.MARKDOWN)
        return

    existing_xi = json.loads(team_row["playing_11"] or "[]")
    existing_imp = json.loads(team_row["impact_players"] or "[]")
    owned_ids = {p["player_id"] for p in squad}
    existing_xi = [pid for pid in existing_xi if pid in owned_ids]
    existing_imp = [pid for pid in existing_imp if pid in owned_ids and pid not in existing_xi]

    session = {
        "auction_id": auction_id,
        "team_name": team_name,
        "stage": "XI",
        "squad": squad,
        "xi_ids": existing_xi,
        "impact_ids": existing_imp,
    }
    set11_sessions[(chat_id, user_id)] = session

    text, markup = render_set11_Menu(session)
    if edit_msg and update.callback_query:
        await update.callback_query.answer()
        await update.callback_query.edit_message_text(text, reply_markup=markup, parse_mode=ParseMode.MARKDOWN)
    else:
        await update.message.reply_text(text, reply_markup=markup, parse_mode=ParseMode.MARKDOWN)


async def set11_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    user_id = update.effective_user.id

    conn = get_db_connection()
    auction_id = None

    if context.args:
        auction_id = context.args[0].upper()
    else:
        row = conn.execute(
            "SELECT auction_id FROM auction_teams WHERE owner_id = ? ORDER BY auction_id DESC LIMIT 1",
            (user_id,)
        ).fetchone()
        if row:
            auction_id = row["auction_id"]
        elif chat_id in live_auctions:
            await update.message.reply_text("⚠️ Please ask the Auctioneer to run `/end_auction` first so teams are saved before setting Playing 11.")
            conn.close()
            return

    if not auction_id:
        conn.close()
        await update.message.reply_text("📌 Usage: `/set11 <auction_id>` (e.g., `/set11 AUC-1A2B3C`)", parse_mode=ParseMode.MARKDOWN)
        return

    auc_row = conn.execute("SELECT * FROM auctions WHERE auction_id = ?", (auction_id,)).fetchone()
    teams_rows = conn.execute(
        "SELECT * FROM auction_teams WHERE auction_id = ? ORDER BY team_name ASC",
        (auction_id,)
    ).fetchall()
    conn.close()

    if not auc_row or not teams_rows:
        await update.message.reply_text(f"❌ Auction `{auction_id}` not found or has no saved teams.", parse_mode=ParseMode.MARKDOWN)
        return

    # If user is the Auctioneer of this auction, show team selection buttons (up to 10 teams)
    if auc_row["auctioneer_id"] == user_id or user_id == SUPER_ADMIN_ID:
        buttons, row = [], []
        for t in teams_rows[:10]:
            t_name = t["team_name"]
            row.append(InlineKeyboardButton(f"🛡 {t_name}", callback_data=f"s11_pick_{auction_id}_{t_name}"))
            if len(row) == 2:
                buttons.append(row)
                row = []
        if row:
            buttons.append(row)
        await update.message.reply_text(
            f"🔨 *Select a team to set Playing 11 & Impact Players* (`{auction_id}`):",
            reply_markup=InlineKeyboardMarkup(buttons),
            parse_mode=ParseMode.MARKDOWN
        )
        return

    team_row = next((t for t in teams_rows if t["owner_id"] == user_id), None)
    if not team_row:
        await update.message.reply_text(f"❌ You do not own a team in Auction `{auction_id}`.", parse_mode=ParseMode.MARKDOWN)
        return

    await _start_set11_session_for_team(update, context, chat_id, user_id, auction_id, team_row["team_name"], edit_msg=False)

def build_ranking_view(auction_id: str) -> Optional[Tuple[str, InlineKeyboardMarkup]]:
    conn = get_db_connection()
    auc_row = conn.execute("SELECT * FROM auctions WHERE auction_id = ?", (auction_id,)).fetchone()
    teams = conn.execute("SELECT * FROM auction_teams WHERE auction_id = ?", (auction_id,)).fetchall()
    conn.close()

    if not auc_row or not teams:
        return None

    conn_auto = get_db_connection()
    leaderboard = []
    for t in teams:
        xi_ids = json.loads(t["playing_11"] or "[]")
        imp_ids = json.loads(t["impact_players"] or "[]")
        has_xi = len(xi_ids) == 11
        if has_xi:
            pts, _, subs, _ = calculate_effective_team_points(xi_ids, imp_ids)
        else:
            squad_rows = conn_auto.execute("""
                SELECT m.* FROM master_players m
                JOIN auction_purchases ap ON m.player_id = ap.player_id
                WHERE ap.auction_id = ? AND ap.team_name = ?
                ORDER BY m.points DESC, m.player_id ASC
            """, (auction_id, t["team_name"])).fetchall()
            squad = [dict(r) for r in squad_rows]
            ind_cnt = sum(1 for p in squad if p["nationality"].lower() == "indian")
            if 11 <= len(squad) <= 15 and ind_cnt >= 7:
                auto_xi_ids = [p["player_id"] for p in squad[:11]]
                auto_imp_ids = [p["player_id"] for p in squad[11:15]]
                pts, _, subs, _ = calculate_effective_team_points(auto_xi_ids, auto_imp_ids)
            else:
                pts, subs = 0.0, []
        leaderboard.append((t["team_name"], t["owner_name"], pts, subs, has_xi))
    conn_auto.close()

    leaderboard.sort(key=lambda x: x[2], reverse=True)
    lines = [
        f"🏆 *FANTASY STANDINGS — {auction_id} ({auc_row['league_type']})* 🏆",
        "━━━━━━━━━━━━━━━━━━━━",
        "_Tap any team button below to inspect their full squad & player points:_\n"
    ]
    buttons, row = [], []
    for rank, (t_name, o_name, pts, subs, has_xi) in enumerate(leaderboard, 1):
        medal = {1: "🥇", 2: "🥈", 3: "🥉"}.get(rank, f"#{rank}")
        xi_status = "" if has_xi else " ⚠️ _(XI not set)_"
        lines.append(f"{medal} *{t_name}* ({o_name}) — *{pts:.1f} Pts*{xi_status}")
        for s in subs:
            lines.append(f"   └ _{s}_")

        btn_text = f"{medal} {t_name} — {pts:.1f} Pts"
        row.append(InlineKeyboardButton(btn_text, callback_data=f"rk_team_{auction_id}_{t_name}"))
        if len(row) == 2:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)

    return "\n".join(lines), InlineKeyboardMarkup(buttons)

async def ranking_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    conn = get_db_connection()
    if context.args:
        auction_id = context.args[0].upper()
    else:
        row = conn.execute("SELECT auction_id FROM auctions WHERE chat_id = ? ORDER BY auction_id DESC LIMIT 1", (update.effective_chat.id,)).fetchone()
        if not row:
            conn.close()
            await update.message.reply_text("📌 Usage: `/ranking <auction_unique_id>`", parse_mode=ParseMode.MARKDOWN)
            return
        auction_id = row["auction_id"]
    conn.close()

    view = build_ranking_view(auction_id)
    if not view:
        await update.message.reply_text(f"❌ Auction `{auction_id}` not found.", parse_mode=ParseMode.MARKDOWN)
        return

    text, markup = view
    await update.message.reply_text(text, reply_markup=markup, parse_mode=ParseMode.MARKDOWN)

async def add_scorer_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != SUPER_ADMIN_ID:
        await update.message.reply_text("❌ Only the Bot Creator can add scorers.")
        return
    target = extract_target_user(update, context)
    if not target:
        await update.message.reply_text("📌 Reply to a user or pass their ID: `/add_scorer <user_id>`", parse_mode=ParseMode.MARKDOWN)
        return
    conn = get_db_connection()
    conn.execute("INSERT OR REPLACE INTO scorers (user_id, username) VALUES (?, ?)", target)
    conn.commit()
    conn.close()
    await update.message.reply_text(f"✅ *{target[1]}* is now an authorized Scorer!", parse_mode=ParseMode.MARKDOWN)

async def remove_scorer_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != SUPER_ADMIN_ID:
        await update.message.reply_text("❌ Only the Bot Creator can remove scorers.")
        return
    target = extract_target_user(update, context)
    if not target:
        await update.message.reply_text("📌 Reply to a user or pass their ID: `/remove_scorer <user_id>`", parse_mode=ParseMode.MARKDOWN)
        return
    conn = get_db_connection()
    conn.execute("DELETE FROM scorers WHERE user_id = ?", (target[0],))
    conn.commit()
    conn.close()
    await update.message.reply_text(f"🗑 Removed *{target[1]}* from scorers.", parse_mode=ParseMode.MARKDOWN)

async def add_points_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_scorer(update.effective_user.id):
        await update.message.reply_text("❌ Only authorized Scorers can update player points.")
        return
    if len(context.args) < 2:
        await update.message.reply_text("📌 Usage: `/add_points <player_id or name> <points>`", parse_mode=ParseMode.MARKDOWN)
        return
    try:
        pts = float(context.args[-1])
    except ValueError:
        await update.message.reply_text("❌ Points must be a numeric value.")
        return

    p = find_player_master(" ".join(context.args[:-1]))
    if not p:
        await update.message.reply_text("❌ Player not found.")
        return

    new_total = p["points"] + pts
    conn = get_db_connection()
    conn.execute("UPDATE master_players SET points = ? WHERE player_id = ?", (new_total, p["player_id"]))
    conn.commit()
    conn.close()
    await update.message.reply_text(f"✅ Added *{pts:+.1f} pts* to *{escape_md(p['name'])}* (`#{p['player_id']}` - {p['league']}). Total: *{new_total:.1f} pts*", parse_mode=ParseMode.MARKDOWN)

async def set_points_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_scorer(update.effective_user.id):
        await update.message.reply_text("❌ Only authorized Scorers can set player points.")
        return
    if len(context.args) < 2:
        await update.message.reply_text("📌 Usage: `/set_points <player_id or name> <total_points>`", parse_mode=ParseMode.MARKDOWN)
        return
    try:
        pts = float(context.args[-1])
    except ValueError:
        await update.message.reply_text("❌ Points must be a numeric value.")
        return

    p = find_player_master(" ".join(context.args[:-1]))
    if not p:
        await update.message.reply_text("❌ Player not found.")
        return

    conn = get_db_connection()
    conn.execute("UPDATE master_players SET points = ? WHERE player_id = ?", (pts, p["player_id"]))
    conn.commit()
    conn.close()
    await update.message.reply_text(f"✅ Set total points of *{escape_md(p['name'])}* (`#{p['player_id']}` - {p['league']}) to *{pts:.1f} pts*.", parse_mode=ParseMode.MARKDOWN)

def render_top_players_page(page: int, league: str = "ALL") -> Tuple[str, InlineKeyboardMarkup]:
    league_norm = (league or "ALL").upper()
    if league_norm not in ("ALL", "IPL", "WPL"):
        league_norm = "ALL"

    offset = page * 10
    conn = get_db_connection()
    if league_norm in ("IPL", "WPL"):
        rows = conn.execute(
            "SELECT * FROM master_players WHERE league = ? ORDER BY points DESC, player_id ASC LIMIT 10 OFFSET ?",
            (league_norm, offset)
        ).fetchall()
        cnt_row = conn.execute(
            "SELECT COUNT(*) AS cnt FROM master_players WHERE league = ?",
            (league_norm,)
        ).fetchone()
    else:
        rows = conn.execute(
            "SELECT * FROM master_players ORDER BY points DESC, player_id ASC LIMIT 10 OFFSET ?",
            (offset,)
        ).fetchall()
        cnt_row = conn.execute("SELECT COUNT(*) AS cnt FROM master_players").fetchone()
    total = cnt_row["cnt"] if isinstance(cnt_row, dict) else cnt_row[0]
    conn.close()

    header_title = f"TOP {league_norm} FANTASY PLAYERS" if league_norm != "ALL" else "TOP FANTASY PLAYERS"
    lines = [f"🌟 *{header_title} (Page {page + 1})* 🌟", "━━━━━━━━━━━━━━━━━━━━"]
    if not rows:
        lines.append("_No players found for this filter._")
    else:
        for idx, r in enumerate(rows, offset + 1):
            lines.append(f"*{idx}.* *{escape_md(r['name'])}* (`#{r['player_id']}` | {r['league']}) — *{r['points']:.1f} Pts*")

    keyboard_rows = []
    nav = []
    if page > 0:
        nav.append(InlineKeyboardButton("⬅️ Previous", callback_data=f"topp_{league_norm}_{page - 1}"))
    if offset + 10 < total:
        nav.append(InlineKeyboardButton("Next ➡️", callback_data=f"topp_{league_norm}_{page + 1}"))
    if nav:
        keyboard_rows.append(nav)

    filter_row = [
        InlineKeyboardButton("🏏 IPL" + (" ✅" if league_norm == "IPL" else ""), callback_data="topp_IPL_0"),
        InlineKeyboardButton("🏆 WPL" + (" ✅" if league_norm == "WPL" else ""), callback_data="topp_WPL_0"),
        InlineKeyboardButton("🌐 All" + (" ✅" if league_norm == "ALL" else ""), callback_data="topp_ALL_0"),
    ]
    keyboard_rows.append(filter_row)

    return "\n".join(lines), InlineKeyboardMarkup(keyboard_rows)

async def top_players_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    league_arg = "ALL"
    if context.args and context.args[0].upper() in ("IPL", "WPL", "ALL"):
        league_arg = context.args[0].upper()
    else:
        auction = live_auctions.get(update.effective_chat.id)
        if auction and auction.league_type in ("IPL", "WPL"):
            league_arg = auction.league_type

    text, markup = render_top_players_page(0, league=league_arg)
    await update.message.reply_text(text, reply_markup=markup, parse_mode=ParseMode.MARKDOWN)

# ==============================================================================
# CALLBACK QUERY HANDLER (BUTTON CLICKS)
# ==============================================================================
async def callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    data = query.data
    chat_id = query.message.chat.id
    user = query.from_user

    # 1. Ranking Team Button Click & Back Button
    if data.startswith("rk_team_"):
        # Format: rk_team_<auction_id>_<team_name>
        rest = data.replace("rk_team_", "", 1)
        auction_id, team_name = rest.split("_", 1)
        details = format_saved_team_details(auction_id, team_name)
        if not details:
            await query.answer("Team details not found.", show_alert=True)
            return
        back_kb = InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Back to Ranking", callback_data=f"rk_back_{auction_id}")]])
        await query.answer()
        await query.edit_message_text(details, reply_markup=back_kb, parse_mode=ParseMode.MARKDOWN)
        return

    if data.startswith("rk_back_"):
        auction_id = data.replace("rk_back_", "", 1)
        view = build_ranking_view(auction_id)
        if not view:
            await query.answer("Ranking not found.", show_alert=True)
            return
        text, markup = view
        await query.answer()
        await query.edit_message_text(text, reply_markup=markup, parse_mode=ParseMode.MARKDOWN)
        return

    # 2. Interactive /set11 Callbacks
    if data.startswith("s11_"):
        if data.startswith("s11_pick_"):
            rest = data.replace("s11_pick_", "", 1)
            auction_id, team_name = rest.split("_", 1)
            await _start_set11_session_for_team(update, context, chat_id, user.id, auction_id, team_name, edit_msg=True)
            return
        session = set11_sessions.get((chat_id, user.id))
        if not session:
            await query.answer("⚠️ This Playing 11 session has expired or belongs to another user. Run /set11 again.", show_alert=True)
            return

        p_map = {p["player_id"]: p for p in session["squad"]}
        xi_ids = session["xi_ids"]
        imp_ids = session["impact_ids"]

        if data.startswith("s11_xi_"):
            pid = int(data.replace("s11_xi_", ""))
            if pid in xi_ids:
                xi_ids.remove(pid)
            else:
                if len(xi_ids) >= 11:
                    await query.answer("❌ You have already selected 11 players! Deselect one first or proceed.", show_alert=True)
                    return
                cand = p_map[pid]
                curr_xi = [p_map[x] for x in xi_ids]
                f_cnt = sum(1 for x in curr_xi if x["nationality"].lower() == "foreigner")
                wk_cnt = sum(1 for x in curr_xi if x["role"].lower() == "wicketkeeper")

                if cand["nationality"].lower() == "foreigner" and f_cnt >= 4:
                    await query.answer("❌ Maximum 4 Overseas (Foreign) players are allowed in Playing 11!", show_alert=True)
                    return
                if len(xi_ids) == 10 and wk_cnt == 0 and cand["role"].lower() != "wicketkeeper":
                    await query.answer("❌ Your Playing 11 must contain at least 1 Wicketkeeper! Please select a Wicketkeeper for the 11th spot.", show_alert=True)
                    return

                xi_ids.append(pid)
                if pid in imp_ids:
                    imp_ids.remove(pid)
            await query.answer()
            text, markup = render_set11_Menu(session)
            await query.edit_message_text(text, reply_markup=markup, parse_mode=ParseMode.MARKDOWN)
            return

        if data == "s11_to_imp":
            if len(xi_ids) != 11:
                await query.answer("❌ Please select exactly 11 players first!", show_alert=True)
                return
            wk_cnt = sum(1 for x in xi_ids if p_map[x]["role"].lower() == "wicketkeeper")
            if wk_cnt < 1:
                await query.answer("❌ At least 1 Wicketkeeper is mandatory in Playing 11!", show_alert=True)
                return
            session["stage"] = "IMPACT"
            await query.answer()
            text, markup = render_set11_Menu(session)
            await query.edit_message_text(text, reply_markup=markup, parse_mode=ParseMode.MARKDOWN)
            return

        if data == "s11_back_xi":
            session["stage"] = "XI"
            await query.answer()
            text, markup = render_set11_Menu(session)
            await query.edit_message_text(text, reply_markup=markup, parse_mode=ParseMode.MARKDOWN)
            return

        if data.startswith("s11_imp_"):
            pid = int(data.replace("s11_imp_", ""))
            if pid in imp_ids:
                imp_ids.remove(pid)
            else:
                if len(imp_ids) >= 4:
                    await query.answer("❌ You can select a maximum of 4 Impact Players!", show_alert=True)
                    return
                imp_ids.append(pid)
            await query.answer()
            text, markup = render_set11_Menu(session)
            await query.edit_message_text(text, reply_markup=markup, parse_mode=ParseMode.MARKDOWN)
            return

        if data == "s11_submit":
            if len(xi_ids) != 11:
                await query.answer("❌ Please select 11 players for your Playing 11 first!", show_alert=True)
                return
            curr_xi = [p_map[x] for x in xi_ids]
            f_cnt = sum(1 for x in curr_xi if x["nationality"].lower() == "foreigner")
            wk_cnt = sum(1 for x in curr_xi if x["role"].lower() == "wicketkeeper")
            if f_cnt > 4:
                await query.answer("❌ Max 4 Foreigners allowed in Playing 11!", show_alert=True)
                return
            if wk_cnt < 1:
                await query.answer("❌ At least 1 Wicketkeeper is mandatory in Playing 11!", show_alert=True)
                return

            conn = get_db_connection()
            conn.execute(
                "UPDATE auction_teams SET playing_11 = ?, impact_players = ? WHERE auction_id = ? AND team_name = ?",
                (json.dumps(xi_ids), json.dumps(imp_ids), session["auction_id"], session["team_name"])
            )
            conn.commit()
            conn.close()

            xi_names = [f"{i}. {escape_md(p_map[pid]['name'])} ({p_map[pid]['role']})" + (" ✈️" if p_map[pid]["nationality"].lower() == "foreigner" else "")
                        for i, pid in enumerate(xi_ids, 1)]
            imp_names = [f"{i}. {escape_md(p_map[pid]['name'])} ({p_map[pid]['role']})" + (" ✈️" if p_map[pid]["nationality"].lower() == "foreigner" else "")
                         for i, pid in enumerate(imp_ids, 1)]

            summary_text = (
                f"✅ *PLAYING 11 & IMPACT PLAYERS SAVED!*\n"
                f"🛡 *Team:* *{session['team_name']}* (`{session['auction_id']}`)\n"
                f"✈️ Foreigners in XI: {f_cnt}/4 | 🧤 Wicketkeepers: {wk_cnt}\n\n"
                f"🏏 *Playing 11:*\n" + "\n".join(xi_names) + "\n\n"
                f"⚡ *Impact Players ({len(imp_ids)}/4):*\n" + ("\n".join(imp_names) if imp_names else "_None selected_")
            )
            set11_sessions.pop((chat_id, user.id), None)
            await query.answer("✅ Team Saved Successfully!")
            await query.edit_message_text(summary_text, parse_mode=ParseMode.MARKDOWN)
            return

    # 3. League Selection
    if data.startswith("setup_league_"):
        if chat_id in live_auctions:
            await query.answer("⚠️ Please end the ongoing auction using /end_auction first!", show_alert=True)
            return
        league = data.replace("setup_league_", "")
        live_auctions[chat_id] = LiveAuction(chat_id, league)
        btn = [[InlineKeyboardButton("🔨 Become Auctioneer", callback_data="become_auctioneer")]]
        await query.edit_message_text(
            f"✅ *Mock {league} Auction Selected!*\n\nClick the button below to become the Auctioneer:",
            reply_markup=InlineKeyboardMarkup(btn),
            parse_mode=ParseMode.MARKDOWN
        )
        return

    # 4. Become Auctioneer
    if data == "become_auctioneer":
        auction = live_auctions.get(chat_id)
        if not auction:
            await query.answer("No active auction setup!", show_alert=True)
            return
        if auction.auctioneer_id is not None:
            await query.answer(f"{unescape_md(auction.auctioneer_name)} is already the Auctioneer!", show_alert=True)
            return
        auction.auctioneer_id = user.id
        auction.auctioneer_name = escape_md(f"@{user.username}" if user.username else user.full_name)
        await query.edit_message_text(
            f"🔨 *{auction.auctioneer_name}* is now the *{auction.league_type} Auctioneer*!\n\n"
            f"⚙️ Current Conditions: `{auction.purse_limit} Cr | Max {auction.max_players} | Min {auction.min_players} | Max {auction.max_foreign} Foreigners | Min 1 WK`\n"
            f"• Change rules: `/set_conditions <purse> <max> <min> <foreign>`\n"
            f"• Add team owners: `/add_owner` (reply to user)\n"
            f"• Change auctioneer anytime: `/change_auctioneer`\n"
            f"• Start auction: `/start_auction`",
            parse_mode=ParseMode.MARKDOWN
        )
        return

    # 5. Pagination & League Filter for Top Players
    if data.startswith("topp_"):
        payload = data.replace("topp_", "", 1)
        if "_" in payload:
            lg, pg_str = payload.rsplit("_", 1)
            page = int(pg_str)
            text, markup = render_top_players_page(page, league=lg)
        else:
            page = int(payload)
            text, markup = render_top_players_page(page, league="ALL")
        await query.answer()
        await query.edit_message_text(text, reply_markup=markup, parse_mode=ParseMode.MARKDOWN)
        return

    # Post-auction owner replacement (saved DB)
    if data.startswith("rep_saved_"):
        rest = data.replace("rep_saved_", "", 1)
        auction_id, team_name = rest.split("_", 1)
        pending = pending_saved_replace.get((chat_id, user.id))
        if not pending or pending[0] != auction_id:
            await query.answer("Replacement request expired. Run /replace_owner again.", show_alert=True)
            return
        _, new_uid, new_uname = pending
        conn = get_db_connection()
        auc_row = conn.execute("SELECT * FROM auctions WHERE auction_id = ?", (auction_id,)).fetchone()
        if not auc_row or (auc_row["auctioneer_id"] != user.id and user.id != SUPER_ADMIN_ID):
            conn.close()
            await query.answer("Only the Auctioneer can replace owners!", show_alert=True)
            return
        conn.execute(
            "UPDATE auction_teams SET owner_id = ?, owner_name = ? WHERE auction_id = ? AND team_name = ?",
            (new_uid, new_uname, auction_id, team_name)
        )
        conn.commit()
        conn.close()
        pending_saved_replace.pop((chat_id, user.id), None)
        await query.answer("Owner updated!")
        await query.edit_message_text(
            f"🔄 Updated *{team_name}* owner in `{auction_id}` to *{new_uname}* (`{new_uid}`).",
            parse_mode=ParseMode.MARKDOWN
        )
        return

    # Post-auction DB-backed /trade callbacks
    if data.startswith("ptrd_"):
        if data.startswith("ptrd_take_"):
            trade_id = data.replace("ptrd_take_", "", 1)
            tr = post_trades.get(trade_id)
            if not tr:
                await query.answer("Trade expired or completed.", show_alert=True)
                return
            auc_id = tr["auction_id"]
            conn = get_db_connection()
            auc_row = conn.execute("SELECT * FROM auctions WHERE auction_id = ?", (auc_id,)).fetchone()
            enabled = bool(auc_row["post_trade_enabled"]) if auc_row and "post_trade_enabled" in auc_row.keys() else False
            if not enabled:
                conn.close()
                await query.answer("Post-auction trading is disabled!", show_alert=True)
                return
            buyer_row = conn.execute(
                "SELECT * FROM auction_teams WHERE auction_id = ? AND owner_id = ?",
                (auc_id, user.id)
            ).fetchone()
            if not buyer_row:
                conn.close()
                await query.answer("Only registered Team Owners can trade!", show_alert=True)
                return
            if buyer_row["team_name"] == tr["seller_team"]:
                conn.close()
                await query.answer("You cannot trade with yourself!", show_alert=True)
                return
            buyer_purse = float(buyer_row["remaining_purse"])
            sp_price = float(tr["seller_player"]["sold_price"])
            rows = conn.execute("""
                SELECT m.player_id, m.name, ap.sold_price
                FROM auction_purchases ap
                JOIN master_players m ON ap.player_id = m.player_id
                WHERE ap.auction_id = ? AND ap.team_name = ?
            """, (auc_id, buyer_row["team_name"])).fetchall()
            conn.close()
            buttons = []
            for r in rows:
                bp_price = float(r["sold_price"])
                if round(bp_price + buyer_purse, 2) >= round(sp_price, 2):
                    buttons.append([InlineKeyboardButton(f"{r['name']} ({bp_price:.1f} Cr)", callback_data=f"ptrd_off_{trade_id}_{r['player_id']}")])
            if not buttons:
                await query.answer("No eligible player (offered price + remaining purse < target price)!", show_alert=True)
                return
            await query.answer()
            await query.message.reply_text(
                f"🔁 *{buyer_row['team_name']}*, select which player to offer for *{escape_md(tr['seller_player']['name'])}* ({sp_price:.1f} Cr):",
                reply_markup=InlineKeyboardMarkup(buttons),
                parse_mode=ParseMode.MARKDOWN
            )
            return

        if data.startswith("ptrd_off_"):
            rest = data.replace("ptrd_off_", "", 1)
            trade_id, bp_id_str = rest.rsplit("_", 1)
            bp_id = int(bp_id_str)
            tr = post_trades.get(trade_id)
            if not tr:
                await query.answer("Trade expired.", show_alert=True)
                return
            auc_id = tr["auction_id"]
            conn = get_db_connection()
            buyer_row = conn.execute(
                "SELECT * FROM auction_teams WHERE auction_id = ? AND owner_id = ?",
                (auc_id, user.id)
            ).fetchone()
            if not buyer_row or buyer_row["team_name"] == tr["seller_team"]:
                conn.close()
                await query.answer("Invalid buyer.", show_alert=True)
                return
            bp_row = conn.execute("""
                SELECT m.player_id, m.name, ap.sold_price
                FROM auction_purchases ap
                JOIN master_players m ON ap.player_id = m.player_id
                WHERE ap.auction_id = ? AND ap.team_name = ? AND ap.player_id = ?
            """, (auc_id, buyer_row["team_name"], bp_id)).fetchone()
            conn.close()
            if not bp_row:
                await query.answer("Player not found in your squad.", show_alert=True)
                return
            buyer_purse = float(buyer_row["remaining_purse"])
            sp_price = float(tr["seller_player"]["sold_price"])
            bp_price = float(bp_row["sold_price"])
            if round(bp_price + buyer_purse, 2) < round(sp_price, 2):
                await query.answer("Purse limit would be breached!", show_alert=True)
                return
            tr["buyer_team"] = buyer_row["team_name"]
            tr["buyer_id"] = user.id
            tr["buyer_player"] = {"player_id": bp_row["player_id"], "name": bp_row["name"], "sold_price": bp_price}
            confirm_kb = InlineKeyboardMarkup([
                [
                    InlineKeyboardButton("✅ Confirm Trade", callback_data=f"ptrd_ok_{trade_id}"),
                    InlineKeyboardButton("❌ Reject", callback_data=f"ptrd_no_{trade_id}"),
                ]
            ])
            await query.answer("Offer sent for confirmation!")
            await query.edit_message_text(
                f"🤝 *POST-AUCTION TRADE CONFIRMATION REQUIRED!*\n"
                f"• *{tr['seller_team']}* gives: *{escape_md(tr['seller_player']['name'])}* ({sp_price:.1f} Cr)\n"
                f"• *{tr['buyer_team']}* gives: *{escape_md(bp_row['name'])}* ({bp_price:.1f} Cr)\n"
                f"Only *{tr['seller_team']}* owner can confirm or reject:",
                reply_markup=confirm_kb,
                parse_mode=ParseMode.MARKDOWN
            )
            return

        if data.startswith("ptrd_ok_") or data.startswith("ptrd_no_"):
            is_ok = data.startswith("ptrd_ok_")
            trade_id = data.replace("ptrd_ok_" if is_ok else "ptrd_no_", "", 1)
            tr = post_trades.get(trade_id)
            if not tr:
                await query.answer("Trade already processed or expired.", show_alert=True)
                return
            if user.id != tr["seller_id"]:
                await query.answer(f"Only the owner of {tr['seller_team']} can confirm/reject!", show_alert=True)
                return
            if not is_ok:
                post_trades.pop(trade_id, None)
                await query.answer("Trade rejected.")
                await query.edit_message_text("❌ *Trade rejected.*")
                return
            auc_id = tr["auction_id"]
            sp = tr["seller_player"]
            bp = tr["buyer_player"]
            conn = get_db_connection()
            s_team = conn.execute("SELECT * FROM auction_teams WHERE auction_id = ? AND team_name = ?", (auc_id, tr["seller_team"])).fetchone()
            b_team = conn.execute("SELECT * FROM auction_teams WHERE auction_id = ? AND team_name = ?", (auc_id, tr["buyer_team"])).fetchone()
            if not s_team or not b_team:
                conn.close()
                await query.answer("Teams not found.", show_alert=True)
                return
            diff = round(float(sp["sold_price"]) - float(bp["sold_price"]), 2)
            s_purse = round(float(s_team["remaining_purse"]) + diff, 2)
            b_purse = round(float(b_team["remaining_purse"]) - diff, 2)
            if s_purse < 0 or b_purse < 0:
                conn.close()
                await query.answer("Purse limit would be breached!", show_alert=True)
                return
            conn.execute("UPDATE auction_purchases SET team_name = ? WHERE auction_id = ? AND player_id = ?", (tr["buyer_team"], auc_id, sp["player_id"]))
            conn.execute("UPDATE auction_purchases SET team_name = ? WHERE auction_id = ? AND player_id = ?", (tr["seller_team"], auc_id, bp["player_id"]))
            conn.execute("UPDATE auction_teams SET remaining_purse = ? WHERE auction_id = ? AND team_name = ?", (s_purse, auc_id, tr["seller_team"]))
            conn.execute("UPDATE auction_teams SET remaining_purse = ? WHERE auction_id = ? AND team_name = ?", (b_purse, auc_id, tr["buyer_team"]))
            conn.commit()
            conn.close()
            post_trades.pop(trade_id, None)
            await query.answer("Trade completed!")
            await query.edit_message_text(
                f"✅ *POST-AUCTION TRADE COMPLETED!* (`{auc_id}`)\n"
                f"• *{tr['seller_team']}* received *{escape_md(bp['name'])}* | Purse: `{s_purse:.1f} Cr`\n"
                f"• *{tr['buyer_team']}* received *{escape_md(sp['name'])}* | Purse: `{b_purse:.1f} Cr`",
                parse_mode=ParseMode.MARKDOWN
            )
            return

    auction = live_auctions.get(chat_id)
    if not auction:
        await query.answer("No active auction in this chat.", show_alert=True)
        return

    # 6. Owner Assignment / Removal / Replacement (Auctioneer Only)
    if data.startswith(("assign_team_", "rm_owner_", "rep_owner_")):
        if user.id != auction.auctioneer_id:
            await query.answer("Only the Auctioneer can manage team owners!", show_alert=True)
            return

        if data.startswith("assign_team_"):
            t_name = data.replace("assign_team_", "")
            if not auction.pending_owner or t_name not in auction.available_teams:
                await query.answer("Team unavailable or request expired.", show_alert=True)
                return
            u_id, u_name = auction.pending_owner
            auction.available_teams.remove(t_name)
            auction.teams[t_name] = {"owner_id": u_id, "owner_name": u_name, "purse": auction.purse_limit, "squad": []}
            auction.pending_owner = None
            await query.edit_message_text(f"✅ Assigned *{t_name}* to *{u_name}* (Purse: {auction.purse_limit} Cr)!", parse_mode=ParseMode.MARKDOWN)

        elif data.startswith("rm_owner_"):
            t_name = data.replace("rm_owner_", "")
            info = auction.teams.pop(t_name, None)
            if info:
                auction.available_teams.append(t_name)
                for p in info["squad"]:
                    auction.sold_player_ids.discard(p["player_id"])
                    if p["player_id"] not in auction.unsold_player_ids:
                        auction.unsold_player_ids.append(p["player_id"])
                await query.edit_message_text(f"🗑 Removed *{t_name}* ({info['owner_name']}). Their {len(info['squad'])} bought players moved to Unsold list.", parse_mode=ParseMode.MARKDOWN)

        elif data.startswith("rep_owner_"):
            t_name = data.replace("rep_owner_", "")
            if t_name in auction.teams and auction.pending_replace_user:
                old_name = auction.teams[t_name]["owner_name"]
                u_id, u_name = auction.pending_replace_user
                auction.teams[t_name]["owner_id"] = u_id
                auction.teams[t_name]["owner_name"] = u_name
                auction.pending_replace_user = None
                await query.edit_message_text(f"🔄 Replaced *{old_name}* with *{u_name}* as owner of *{t_name}*!", parse_mode=ParseMode.MARKDOWN)
        return

    # 6.5. /edit_team Callbacks (Auctioneer Only)
    if data.startswith("edteam_"):
        if user.id != auction.auctioneer_id:
            await query.answer("Only the Auctioneer can edit teams!", show_alert=True)
            return
        if data == "edteam_back":
            buttons, row = [], []
            for t_name in auction.teams.keys():
                row.append(InlineKeyboardButton(f"🛡 {t_name}", callback_data=f"edteam_sel_{t_name}"))
                if len(row) == 3:
                    buttons.append(row)
                    row = []
            if row:
                buttons.append(row)
            await query.answer()
            await query.edit_message_text("🛠 *Select a team to edit:*", reply_markup=InlineKeyboardMarkup(buttons), parse_mode=ParseMode.MARKDOWN)
            return
        if data.startswith("edteam_sel_"):
            t_name = data.replace("edteam_sel_", "", 1)
            if t_name not in auction.teams:
                await query.answer("Team not found.", show_alert=True)
                return
            text, markup = render_edit_team_menu(auction, t_name)
            await query.answer()
            await query.edit_message_text(text, reply_markup=markup, parse_mode=ParseMode.MARKDOWN)
            return
        if data.startswith("edteam_rm_"):
            rest = data.replace("edteam_rm_", "", 1)
            t_name, pid_str = rest.rsplit("_", 1)
            pid = int(pid_str)
            p = next((x for x in auction.teams.get(t_name, {}).get("squad", []) if x["player_id"] == pid), None)
            if not p:
                await query.answer("Player not found in team.", show_alert=True)
                return
            confirm_kb = InlineKeyboardMarkup([
                [
                    InlineKeyboardButton("✅ Confirm Remove", callback_data=f"edteam_rmok_{t_name}_{pid}"),
                    InlineKeyboardButton("Cancel", callback_data=f"edteam_sel_{t_name}"),
                ]
            ])
            await query.answer()
            await query.edit_message_text(
                f"⚠️ Remove *{escape_md(p['name'])}* ({p['sold_price']:.1f} Cr) from *{t_name}*?",
                reply_markup=confirm_kb,
                parse_mode=ParseMode.MARKDOWN
            )
            return
        if data.startswith("edteam_rmok_"):
            rest = data.replace("edteam_rmok_", "", 1)
            t_name, pid_str = rest.rsplit("_", 1)
            pid = int(pid_str)
            info = auction.teams.get(t_name)
            if info:
                p = next((x for x in info["squad"] if x["player_id"] == pid), None)
                if p:
                    info["squad"].remove(p)
                    info["purse"] = round(info["purse"] + p["sold_price"], 2)
                    auction.sold_player_ids.discard(pid)
                    if pid not in auction.unsold_player_ids:
                        auction.unsold_player_ids.append(pid)
            text, markup = render_edit_team_menu(auction, t_name)
            await query.answer("Removed!")
            await query.edit_message_text(text, reply_markup=markup, parse_mode=ParseMode.MARKDOWN)
            return
        if data.startswith("edteam_add_"):
            t_name = data.replace("edteam_add_", "", 1)
            auction.pending_edit_team = t_name
            await query.answer()
            await query.message.reply_text(
                f"➕ Send a message in chat with `<player_id_or_name> <price>` to add a player to *{t_name}*.",
                parse_mode=ParseMode.MARKDOWN
            )
            return

    # 6.6. /trade Callbacks
    if data.startswith("trd_"):
        if data.startswith("trd_take_"):
            trade_id = data.replace("trd_take_", "", 1)
            tr = auction.pending_trades.get(trade_id)
            if not tr:
                await query.answer("Trade expired or completed.", show_alert=True)
                return
            buyer_team = get_user_team(auction, user.id)
            if not buyer_team:
                await query.answer("Only registered Team Owners can trade!", show_alert=True)
                return
            if buyer_team == tr["seller_team"]:
                await query.answer("You cannot trade with yourself!", show_alert=True)
                return
            buyer_info = auction.teams[buyer_team]
            sp = tr["seller_player"]
            buttons = []
            for bp in buyer_info["squad"]:
                # Offered player's price + buyer remaining purse must be >= seller player's price
                if round(bp["sold_price"] + buyer_info["purse"], 2) >= round(sp["sold_price"], 2):
                    buttons.append([
                        InlineKeyboardButton(
                            f"{bp['name']} ({bp['sold_price']:.1f} Cr)",
                            callback_data=f"trd_off_{trade_id}_{bp['player_id']}"
                        )
                    ])
            if not buttons:
                await query.answer("No eligible player (offered price + remaining purse < target player price)!", show_alert=True)
                return
            await query.answer()
            await query.message.reply_text(
                f"🔁 *{buyer_team}*, select which player to offer for *{escape_md(sp['name'])}* ({sp['sold_price']:.1f} Cr):",
                reply_markup=InlineKeyboardMarkup(buttons),
                parse_mode=ParseMode.MARKDOWN
            )
            return

        if data.startswith("trd_off_"):
            rest = data.replace("trd_off_", "", 1)
            trade_id, bp_id_str = rest.split("_", 1)
            bp_id = int(bp_id_str)
            tr = auction.pending_trades.get(trade_id)
            if not tr:
                await query.answer("Trade expired.", show_alert=True)
                return
            buyer_team = get_user_team(auction, user.id)
            if not buyer_team or buyer_team == tr["seller_team"]:
                await query.answer("Invalid buyer.", show_alert=True)
                return
            buyer_info = auction.teams[buyer_team]
            bp = next((x for x in buyer_info["squad"] if x["player_id"] == bp_id), None)
            if not bp:
                await query.answer("Player not found in your squad.", show_alert=True)
                return
            sp = tr["seller_player"]
            if round(bp["sold_price"] + buyer_info["purse"], 2) < round(sp["sold_price"], 2):
                await query.answer("Purse limit would be breached!", show_alert=True)
                return

            tr["buyer_team"] = buyer_team
            tr["buyer_id"] = user.id
            tr["buyer_player"] = bp

            confirm_kb = InlineKeyboardMarkup([
                [
                    InlineKeyboardButton("✅ Confirm Trade", callback_data=f"trd_ok_{trade_id}"),
                    InlineKeyboardButton("❌ Reject", callback_data=f"trd_no_{trade_id}"),
                ]
            ])
            await query.answer("Offer sent for confirmation!")
            await query.edit_message_text(
                f"🤝 *TRADE CONFIRMATION REQUIRED!*\n"
                f"━━━━━━━━━━━━━━━━━━━━\n"
                f"• *{tr['seller_team']}* gives: *{escape_md(sp['name'])}* ({sp['sold_price']:.1f} Cr)\n"
                f"• *{buyer_team}* gives: *{escape_md(bp['name'])}* ({bp['sold_price']:.1f} Cr)\n\n"
                f"Only *{tr['seller_team']}* owner can confirm or reject this trade:",
                reply_markup=confirm_kb,
                parse_mode=ParseMode.MARKDOWN
            )
            return

        if data.startswith("trd_ok_") or data.startswith("trd_no_"):
            is_ok = data.startswith("trd_ok_")
            trade_id = data.replace("trd_ok_" if is_ok else "trd_no_", "", 1)
            tr = auction.pending_trades.get(trade_id)
            if not tr:
                await query.answer("Trade already processed or expired.", show_alert=True)
                return
            if user.id != tr["seller_id"]:
                await query.answer(f"Only the owner of {tr['seller_team']} can confirm/reject!", show_alert=True)
                return
            if not is_ok:
                auction.pending_trades.pop(trade_id, None)
                await query.answer("Trade rejected.")
                await query.edit_message_text("❌ *Trade rejected.*")
                return

            s_info = auction.teams[tr["seller_team"]]
            b_info = auction.teams[tr["buyer_team"]]
            sp = tr["seller_player"]
            bp = tr["buyer_player"]

            if sp not in s_info["squad"] or bp not in b_info["squad"]:
                auction.pending_trades.pop(trade_id, None)
                await query.answer("One of the players is no longer in the squad.", show_alert=True)
                return

            # Purse adjustment: difference in auction prices
            diff = round(sp["sold_price"] - bp["sold_price"], 2)
            # If sp > bp, buyer pays diff to seller; if bp > sp, seller pays |diff| to buyer
            if diff > 0 and b_info["purse"] < diff:
                await query.answer("Buyer does not have enough purse left!", show_alert=True)
                return
            if diff < 0 and s_info["purse"] < abs(diff):
                await query.answer("Seller does not have enough purse left!", show_alert=True)
                return

            s_info["squad"].remove(sp)
            b_info["squad"].remove(bp)
            s_info["squad"].append(bp)
            b_info["squad"].append(sp)
            b_info["purse"] = round(b_info["purse"] - diff, 2)
            s_info["purse"] = round(s_info["purse"] + diff, 2)
            auction.pending_trades.pop(trade_id, None)

            await query.answer("Trade completed!")
            await query.edit_message_text(
                f"✅ *TRADE COMPLETED!*\n"
                f"• *{tr['seller_team']}* received *{escape_md(bp['name'])}* ({bp['sold_price']:.1f} Cr) | Purse: `{s_info['purse']:.1f} Cr`\n"
                f"• *{tr['buyer_team']}* received *{escape_md(sp['name'])}* ({sp['sold_price']:.1f} Cr) | Purse: `{b_info['purse']:.1f} Cr`",
                parse_mode=ParseMode.MARKDOWN
            )
            return

    # 7. Live Bidding Buttons
    if data.startswith("bid_"):
        if auction.paused:
            await query.answer("⏸ Auction is currently paused!", show_alert=True)
            return
        p = auction.active_player
        if not p:
            await query.answer("No active player on the bidding table!", show_alert=True)
            return

        team_name = get_user_team(auction, user.id)
        if not team_name:
            await query.answer("❌ Only registered Team Owners can bid!", show_alert=True)
            return

        t_info = auction.teams[team_name]

        # Undo Bid (Valid within 3 seconds of placing the top bid)
        if data == "bid_undo":
            if auction.current_bidder_team != team_name or not auction.bid_history:
                await query.answer("You do not hold the current highest bid!", show_alert=True)
                return
            last_team, last_amt, last_ts = auction.bid_history[-1]
            if time.time() - last_ts > 3.0:
                await query.answer("⏳ Undo window (3 seconds) has expired!", show_alert=True)
                return

            auction.bid_history.pop()
            if auction.bid_history:
                prev_team, prev_amt, _ = auction.bid_history[-1]
                auction.current_bidder_team = prev_team
                auction.current_bid = prev_amt
            else:
                auction.current_bidder_team = None
                auction.current_bid = p["base_price"]

            if auction.timer_task:
                auction.timer_task.cancel()
            auction.timer_task = asyncio.create_task(countdown_timer(context, auction))
            await query.answer("↩️ Bid undone! Timer reset to 20s.")
            await query.edit_message_text(
                text=format_player_caption(auction, 20),
                reply_markup=build_bidding_keyboard(auction.current_bidder_team is not None),
                parse_mode=ParseMode.MARKDOWN
            )
            return

        # Place / Increment Bid
        if data == "bid_start":
            if auction.current_bidder_team is not None:
                await query.answer("Opening bid already placed! Use +0.5, +1.0, or +2.0 Cr.", show_alert=True)
                return
            new_bid = p["base_price"]
        else:
            inc = float(data.replace("bid_add_", ""))
            if auction.current_bidder_team is None:
                new_bid = round(p["base_price"] + inc, 2)
            else:
                if auction.current_bidder_team == team_name:
                    await query.answer("You already hold the highest bid!", show_alert=True)
                    return
                new_bid = round(auction.current_bid + inc, 2)

        # Validate Squad Limit, Purse, Mandatory Minimum Purse Reserve, Foreigner Limit, and Mandatory Wicketkeeper Slot
        current_squad_size = len(t_info["squad"])
        if current_squad_size >= auction.max_players:
            await query.answer(f"❌ Squad full ({auction.max_players}/{auction.max_players})!", show_alert=True)
            return

        if new_bid > t_info["purse"]:
            await query.answer(f"❌ Insufficient purse! You have {t_info['purse']:.1f} Cr.", show_alert=True)
            return

        remaining_mandatory_after_this = max(0, auction.min_players - (current_squad_size + 1))
        required_reserve = round(remaining_mandatory_after_this * 0.5, 2)
        max_allowed_bid = round(t_info["purse"] - required_reserve, 2)
        if new_bid > max_allowed_bid:
            await query.answer(
                f"❌ Max bid allowed is {max_allowed_bid:.1f} Cr! You must reserve {required_reserve:.1f} Cr (0.5 Cr × {remaining_mandatory_after_this}) to fill your minimum squad of {auction.min_players}.",
                show_alert=True
            )
            return

        if p["nationality"].lower() == "foreigner":
            f_cnt = sum(1 for x in t_info["squad"] if x["nationality"].lower() == "foreigner")
            if f_cnt >= auction.max_foreign:
                await query.answer(f"❌ Max Foreigner limit ({auction.max_foreign}) reached!", show_alert=True)
                return

        has_wk = any(x["role"].lower() == "wicketkeeper" for x in t_info["squad"])
        if not has_wk and current_squad_size == auction.max_players - 1 and p["role"].lower() != "wicketkeeper":
            await query.answer("❌ Your last squad slot is reserved for a mandatory Wicketkeeper!", show_alert=True)
            return

        auction.current_bid = new_bid
        auction.current_bidder_team = team_name
        auction.bid_history.append((team_name, new_bid, time.time()))

        if auction.timer_task:
            auction.timer_task.cancel()
        auction.timer_task = asyncio.create_task(countdown_timer(context, auction))

        await query.answer(f"✅ Bid placed: {new_bid:.1f} Cr by {team_name}!")
        await query.edit_message_text(
            text=format_player_caption(auction, 20),
            reply_markup=build_bidding_keyboard(True),
            parse_mode=ParseMode.MARKDOWN
        )

# ==============================================================================
# MAIN ENTRYPOINT
# ============================================================================
async def _health_handler(request):
    return web.Response(text="OK - Mock Auction Bot Alive")





async def _run_bot_and_web():
    web_app = web.Application()
    web_app.router.add_get("/", _health_handler)
    web_app.router.add_get("/health", _health_handler)
    runner = web.AppRunner(web_app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", PORT)
    await site.start()
    print(f"🌐 Health server listening on 0.0.0.0:{PORT}")

    try:
        await asyncio.to_thread(init_db)
        print("✅ Database initialized successfully.")
    except Exception as e:
        print(f"⚠️ init_db error: {e}")

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler(["help", "Help"], help_cmd))
    app.add_handler(CommandHandler(["start", "Start"], start_cmd))
    app.add_handler(CommandHandler(["change_auctioneer", "Change_auctioneer"], change_auctioneer_cmd))
    app.add_handler(CommandHandler(["set_conditions", "Set_conditions"], set_conditions_cmd))
    app.add_handler(CommandHandler(["add_owner"], add_owner_cmd))
    app.add_handler(CommandHandler(["remove_owner"], remove_owner_cmd))
    app.add_handler(CommandHandler(["replace_owner"], replace_owner_cmd))
    app.add_handler(CommandHandler(["start_auction", "Start_auction"], start_auction_cmd))
    app.add_handler(CommandHandler(["view_set"], view_set_cmd))
    app.add_handler(CommandHandler(["start_set"], start_set_cmd))
    app.add_handler(CommandHandler(["newplayer"], newplayer_cmd))
    app.add_handler(CommandHandler(["automode"], automode_cmd))
    app.add_handler(CommandHandler(["skip_player", "Skip_player"], skip_player_cmd))
    app.add_handler(CommandHandler(["bring_player"], bring_player_cmd))
    app.add_handler(CommandHandler(["unsold_players", "Unsold_players"], unsold_players_cmd))
    app.add_handler(CommandHandler(["start_unsold_set", "Start_unsold_set"], start_unsold_set_cmd))
    app.add_handler(CommandHandler(["unsold", "Unsold"], unsold_cmd))
    app.add_handler(CommandHandler(["pause_auction", "Pause_auction"], pause_auction_cmd))
    app.add_handler(CommandHandler(["resume_auction", "Resume_auction"], resume_auction_cmd))
    app.add_handler(CommandHandler(["end_auction"], end_auction_cmd))
    app.add_handler(CommandHandler(["purse"], purse_cmd))
    app.add_handler(CommandHandler(["teamlist"], teamlist_cmd))
    app.add_handler(CommandHandler(["myteamlist"], myteamlist_cmd))
    app.add_handler(CommandHandler(["set11"], set11_cmd))
    app.add_handler(CommandHandler(["ranking"], ranking_cmd))
    app.add_handler(CommandHandler(["add_scorer"], add_scorer_cmd))
    app.add_handler(CommandHandler(["remove_scorer"], remove_scorer_cmd))
    app.add_handler(CommandHandler(["add_points"], add_points_cmd))
    app.add_handler(CommandHandler(["set_points"], set_points_cmd))
    app.add_handler(CommandHandler(["top_players"], top_players_cmd))
    app.add_handler(CommandHandler(["bid", "Bid"], bid_cmd))
    app.add_handler(CommandHandler(["sold", "Sold"], sold_cmd))
    app.add_handler(CommandHandler(["edit_team", "Edit_team"], edit_team_cmd))
    app.add_handler(CommandHandler(["trade", "Trade"], trade_cmd))
    app.add_handler(CommandHandler(["trade_toggle", "toggle_trade"], trade_toggle_cmd))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, edit_team_add_text_handler))
    app.add_handler(CallbackQueryHandler(callback_handler))

    async with app:
        await app.start()
        await app.updater.start_polling()
        print(f"🏏 Mock IPL/WPL Auction Bot running with health server on port {PORT}...")
        while True:
            await asyncio.sleep(3600)

def main():
    asyncio.run(_run_bot_and_web())

if __name__ == "__main__":
    main()

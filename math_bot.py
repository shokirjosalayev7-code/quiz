"""
Telegram Ko'p Fanli Test Boti
Turli fanlardan 10 ta savol bilan test o'tkazuvchi bot

aiogram 3.24 yordamida Telegram Bot API bilan ishlaydi
"""

import asyncio
import logging
import random
from typing import Dict, List, Tuple
from dotenv import load_dotenv

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import (
    Message,
    CallbackQuery,
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)
from aiogram.filters.callback_data import CallbackData
from enum import Enum

# Muhit o'zgaruvchilarini yuklash
load_dotenv()

# Konfiguratsiyani import qilish
import config

# Loglarni sozlash
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Bot va dispetcherni ishga tushirish
BOT_TOKEN = config.TOKEN
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN muhit o'zgaruvchilarida topilmadi!")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# ============================================================================
# CALLBACK UCHUN MA'LUMOTLAR STRUKTURASI
# ============================================================================

class SubjectEnum(str, Enum):
    """Fanlar ro'yxati"""
    MATH = "matematika"
    ENGLISH = "ingliz_tili"
    UZBEK = "ona_tili"
    LITERATURE = "adabiyot"
    BIOLOGY = "biologiya"
    CHEMISTRY = "kimyo"
    HISTORY = "tarix"
    WORLD_HISTORY = "jahon_tarix"


class DifficultyEnum(str, Enum):
    """Qiyinlik darajalari"""
    EASY = "oson"
    MEDIUM = "ortacha"
    HARD = "qiyin"


class SubjectCallback(CallbackData, prefix="subject"):
    """Fan tanlash uchun callback ma'lumotlari"""
    subject: SubjectEnum


class DifficultyCallback(CallbackData, prefix="difficulty"):
    """Qiyinlik darajasini tanlash uchun callback"""
    subject: SubjectEnum
    difficulty: DifficultyEnum


class QuestionCallback(CallbackData, prefix="quiz"):
    """Savollarga javoblar uchun callback ma'lumotlari"""
    question_id: int
    answer_id: int
    is_correct: bool


# Fan ma'lumotlarining lug'ati
SUBJECTS = {
    SubjectEnum.MATH: {
        "name": "📐 Matematika",
        "emoji": "🔢",
        "description": "Matematik savollar"
    },
    SubjectEnum.ENGLISH: {
        "name": "🇬🇧 Ingliz Tili",
        "emoji": "🔤",
        "description": "Ingliz tiliga oid savollar"
    },
    SubjectEnum.UZBEK: {
        "name": "🇺🇿 Ona Tili",
        "emoji": "📝",
        "description": "Uzbek tiliga oid savollar"
    },
    SubjectEnum.LITERATURE: {
        "name": "📚 Adabiyot",
        "emoji": "📖",
        "description": "Adabiyotga oid savollar"
    },
    SubjectEnum.BIOLOGY: {
        "name": "🧬 Biologiya",
        "emoji": "🦠",
        "description": "Biologiyaga oid savollar"
    },
    SubjectEnum.CHEMISTRY: {
        "name": "⚗️ Kimyo",
        "emoji": "🧪",
        "description": "Kimyoga oid savollar"
    },
    SubjectEnum.HISTORY: {
        "name": "📜 O'zbek Tarixi",
        "emoji": "🏛️",
        "description": "O'zbek tarihiga oid savollar"
    },
    SubjectEnum.WORLD_HISTORY: {
        "name": "🌍 Jahon Tarixi",
        "emoji": "🗺️",
        "description": "Jahon tarihiga oid savollar"
    }
}

# ============================================================================
# DINAMIK SAVOLLAR GENERATORI - MATEMATIKA
# ============================================================================

def generate_math_easy(question_num: int) -> dict:
    """Oson matematika savoli (qo'shish, ayirish)"""
    operation = random.choice(['+', '-'])
    
    if operation == '+':
        a = random.randint(1, 50)
        b = random.randint(1, 50)
        correct_answer = a + b
        question_text = f"{a} + {b}"
    else:
        a = random.randint(10, 100)
        b = random.randint(1, a - 1)
        correct_answer = a - b
        question_text = f"{a} - {b}"
    
    wrong_answers = []
    while len(wrong_answers) < 3:
        offset = random.randint(-10, 10)
        if offset == 0:
            continue
        wrong = correct_answer + offset
        if wrong > 0 and wrong not in wrong_answers and wrong != correct_answer:
            wrong_answers.append(wrong)
    
    answers = [correct_answer] + wrong_answers
    random.shuffle(answers)
    correct_index = answers.index(correct_answer)
    
    return {
        "id": question_num,
        "question": f"❓ Savol {question_num + 1}/10 (Oson)\n\n{question_text} = ?",
        "answers": [str(ans) for ans in answers],
        "correct": correct_index
    }


def generate_math_medium(question_num: int) -> dict:
    """O'rta qiyinlikdagi matematika savoli (ko'paytirish, bo'lish)"""
    operation = random.choice(['*', '/'])
    
    if operation == '*':
        a = random.randint(2, 15)
        b = random.randint(2, 15)
        correct_answer = a * b
        question_text = f"{a} × {b}"
    else:
        b = random.randint(2, 12)
        quotient = random.randint(2, 20)
        a = b * quotient
        correct_answer = quotient
        question_text = f"{a} ÷ {b}"
    
    wrong_answers = []
    while len(wrong_answers) < 3:
        offset = random.randint(-5, 5)
        if offset == 0:
            continue
        wrong = correct_answer + offset
        if wrong > 0 and wrong not in wrong_answers and wrong != correct_answer:
            wrong_answers.append(wrong)
    
    answers = [correct_answer] + wrong_answers
    random.shuffle(answers)
    correct_index = answers.index(correct_answer)
    
    return {
        "id": question_num,
        "question": f"❓ Savol {question_num + 1}/10 (O'rta)\n\n{question_text} = ?",
        "answers": [str(ans) for ans in answers],
        "correct": correct_index
    }


def generate_math_hard(question_num: int) -> dict:
    """Qiyin matematika savoli"""
    question_type = random.choice(['power', 'equation', 'complex'])
    
    if question_type == 'power':
        base1 = random.randint(2, 5)
        exp1 = random.randint(2, 3)
        base2 = random.randint(2, 5)
        exp2 = random.randint(2, 3)
        correct_answer = (base1 ** exp1) + (base2 ** exp2)
        question_text = f"{base1}^{exp1} + {base2}^{exp2}"
        
    elif question_type == 'equation':
        a = random.randint(10, 30)
        b = random.randint(40, 80)
        correct_answer = b - a
        question_text = f"Agar x + {a} = {b} bo'lsa, x = ?"
        
    else:
        a = random.randint(5, 20)
        b = random.randint(5, 20)
        c = random.randint(2, 5)
        d = random.randint(5, 15)
        correct_answer = (a + b) * c - d
        question_text = f"({a} + {b}) × {c} - {d}"
    
    wrong_answers = []
    while len(wrong_answers) < 3:
        offset = random.randint(-10, 10)
        if offset == 0:
            continue
        wrong = correct_answer + offset
        if wrong > 0 and wrong not in wrong_answers and wrong != correct_answer:
            wrong_answers.append(wrong)
    
    answers = [correct_answer] + wrong_answers
    random.shuffle(answers)
    correct_index = answers.index(correct_answer)
    
    return {
        "id": question_num,
        "question": f"❓ Savol {question_num + 1}/10 (Qiyin)\n\n{question_text} = ?",
        "answers": [str(ans) for ans in answers],
        "correct": correct_index
    }


# ============================================================================
# DINAMIK SAVOLLAR GENERATORI - INGLIZ TILI
# ============================================================================

ENGLISH_QUESTIONS_DATA = [
    ("What is the past tense of 'go'?", ["went", "goes", "gone", "going"], 0),
    ("Which word means 'very happy'?", ["sad", "joyful", "angry", "tired"], 1),
    ("Complete: 'She ___ in London.'", ["live", "lives", "lived", "living"], 1),
    ("What is the opposite of 'hot'?", ["warm", "cold", "cool", "freeze"], 1),
    ("Choose the correct spelling:", ["beautiful", "beautifull", "bueatiful", "beatiful"], 0),
    ("'To sleep' in past tense:", ["sleeped", "sleeps", "slept", "sleeping"], 2),
    ("What does 'happy' mean?", ["sad", "joyful", "tired", "angry"], 1),
    ("Fill in: 'I ___ English every day.'", ["study", "studies", "studied", "studying"], 0),
    ("Opposite of 'big' is:", ["small", "large", "tiny", "huge"], 0),
    ("'Run' in past tense:", ["runned", "ran", "running", "runs"], 1),
]

def generate_english_question(question_num: int) -> dict:
    """Ingliz tilidan savol yaratish"""
    question_text, answers, correct_index = ENGLISH_QUESTIONS_DATA[question_num % len(ENGLISH_QUESTIONS_DATA)]
    
    return {
        "id": question_num,
        "question": f"❓ Savol {question_num + 1}/10\n\n{question_text}",
        "answers": answers,
        "correct": correct_index
    }


# ============================================================================
# DINAMIK SAVOLLAR GENERATORI - ONA TILI (UZBEK)
# ============================================================================

UZBEK_QUESTIONS_DATA = [
    ("'Kitob' so'zining ko'plik shakli:", ["kitoblar", "kitobni", "kitobda", "kitobka"], 0),
    ("Qaysi so'z o'timsizdir?", ["o'qi", "chiz", "yuramoq", "yur"], 3),
    ("'Odam' so'zining hemaya shakli:", ["odam izofati", "odam bilan", "odam vositasi", "odam devoni"], 1),
    ("Qaysi son?", ["qizil", "sakkiz", "katta", "yaxshi"], 1),
    ("'Yozish' feeli qaysi zamonida: 'Men yozdim'?", ["hozirgi", "o'tgan o'tgan", "o'tgan", "kelasi"], 2),
    ("'Bola' so'zining ismlarini qo'l tuting:", ["bolalarni", "bolalar", "bolalarning", "bolalarida"], 1),
    ("Qaysi so'z ot?", ["yaxshi", "askar", "yuri", "sho'nadi"], 1),
    ("'Shirin' so'zi:", ["ot", "sifat", "fel", "ravish"], 1),
    ("Qaysi so'z fe'l?", ["red", "ravshan", "maslah", "o'q"], 3),
    ("'Mektab' so'zining izofa shakli:", ["mektabning", "mektalari", "mektabda", "mektabka"], 0),
]

def generate_uzbek_question(question_num: int) -> dict:
    """Uzbek tilidan savol yaratish"""
    question_text, answers, correct_index = UZBEK_QUESTIONS_DATA[question_num % len(UZBEK_QUESTIONS_DATA)]
    
    return {
        "id": question_num,
        "question": f"❓ Savol {question_num + 1}/10\n\n{question_text}",
        "answers": answers,
        "correct": correct_index
    }


# ============================================================================
# DINAMIK SAVOLLAR GENERATORI - ADABIYOT
# ============================================================================

LITERATURE_QUESTIONS_DATA = [
    ("'Alisher Navoi'ning mashhur asari:", ["Khonum", "Hamsa", "Divan", "Shoh va faqir"], 1),
    ("'Buyuk Ipak Yo'li' kim tomonidan yozilgan?", ["Qodiriy", "Fitrat", "Navoi", "Qadir Amal"], 0),
    ("'Mualliqa' ta'rifi:", ["she'r jangari", "qasida", "rubai", "musammah"], 2),
    ("Mirtemir'ning eng mashhur asari:", ["Anvar-i Suhayli", "Khamsa", "Divan", "Gulistan"], 0),
    ("Firdavosi'ning asarini ko'rsating:", ["Shahnoma", "Rubaiyat", "Divan", "Gulistan"], 0),
    ("Abdulla Qodiriy asariga misol:", ["O'tkan kunlar", "Navobiy", "Khonum", "Hamsa"], 0),
    ("Bahauddin Naqshbandi qaysi adib?", ["she'r", "falsafa", "hikoya", "drama"], 1),
    ("'Fitrat' ni o'zi faoliyati:", ["nasir", "she'ir", "tafsirchi", "hammasini"], 0),
    ("Jadid adabiyotining yo'g'otilavchisi:", ["Qodiriy", "Fitrat", "Navoi", "Avloniy"], 1),
    ("Nomli asarni ko'rsating: 'Onam':", ["she'r", "hikoya", "roman", "drama"], 2),
]

def generate_literature_question(question_num: int) -> dict:
    """Adabiyotdan savol yaratish"""
    question_text, answers, correct_index = LITERATURE_QUESTIONS_DATA[question_num % len(LITERATURE_QUESTIONS_DATA)]
    
    return {
        "id": question_num,
        "question": f"❓ Savol {question_num + 1}/10\n\n{question_text}",
        "answers": answers,
        "correct": correct_index
    }


# ============================================================================
# DINAMIK SAVOLLAR GENERATORI - BIOLOGIYA
# ============================================================================

BIOLOGY_QUESTIONS_DATA = [
    ("Qaysi taomil hujayra asosidan tayyorqaadi?", ["O'simlik", "Hayvon", "Odam", "Protoplazma"], 3),
    ("Quvvat olinadi:", ["O'simlik", "Qushi", "Hayvon", "Mitoxondriya"], 3),
    ("Quyon qanday hayvon:", ["Cho'pchilashtiruvchi", "Go'shtboqar", "Omnivorous", "Cho'pot"], 0),
    ("O'simlikda fotosentez sodir bo'ladi:", ["Hujayrada", "Mitoxondriyada", "Xloroplaatda", "Yadroda"], 2),
    ("Odamda nechta asosiy suyak:", ["206", "186", "220", "150"], 0),
    ("Qon tarkibidagi qizil sellari:", ["Leykositlar", "Eritrositlar", "Tromositlar", "Immunoglobulin"], 1),
    ("Og'iz toshida yotadi:", ["Tez o'sangan", "Belgilar", "Amallar", "Salivar"], 0),
    ("Xromosoma soni turida:", ["46", "44", "48", "52"], 0),
    ("Bemorlikka sabab:", ["Genetika", "Infeksiya", "Muhit", "Hammasini"], 3),
    ("Ferment bu:", ["Protein", "Yog'", "Karbohidrat", "Nukleotid"], 0),
]

def generate_biology_question(question_num: int) -> dict:
    """Biologiyadan savol yaratish"""
    question_text, answers, correct_index = BIOLOGY_QUESTIONS_DATA[question_num % len(BIOLOGY_QUESTIONS_DATA)]
    
    return {
        "id": question_num,
        "question": f"❓ Savol {question_num + 1}/10\n\n{question_text}",
        "answers": answers,
        "correct": correct_index
    }


# ============================================================================
# DINAMIK SAVOLLAR GENERATORI - KIMYO
# ============================================================================

CHEMISTRY_QUESTIONS_DATA = [
    ("Eng yengil element:", ["Hidrogen", "Geliy", "Uglerod", "Azot"], 0),
    ("Suvning kimyoviy formulasi:", ["H2O", "H3O", "H2O2", "HO"], 0),
    ("Natriy va xlor kombinatsiyasi:", ["NaCl", "Na2Cl", "NaCl2", "Na3Cl"], 0),
    ("Kislorod soni atomlarda (O2):", ["1", "2", "3", "4"], 1),
    ("pH 7 maanosi:", ["Neytral", "Asidik", "Asosiy", "Tuzli"], 0),
    ("Qaysi davlatda metallmasdan element:", ["Helium", "Uglerod", "Tez", "Flos"], 1),
    ("Katalizator vazifasi:", ["Reaksiya tezlashtrish", "Energiya berish", "Haroratni ko'tarish", "Mahsulot tuyinish"], 0),
    ("CO2 to'liq nomi:", ["Uglerod bioksidi", "Uglerod monoksidi", "Uglerod trioksidi", "Uglerod oksidi"], 0),
    ("Ishlashlari asosi:", ["Javob", "Nisbiy atom", "Mol kontseptsiyasi", "Elektron"], 1),
    ("Redoks reaksiyasida:", ["Elektron almashtirilmaydi", "Elektron almashtiriladi", "Iona paydo bo'ladi", "Gaz chiqadi"], 1),
]

def generate_chemistry_question(question_num: int) -> dict:
    """Kimyodan savol yaratish"""
    question_text, answers, correct_index = CHEMISTRY_QUESTIONS_DATA[question_num % len(CHEMISTRY_QUESTIONS_DATA)]
    
    return {
        "id": question_num,
        "question": f"❓ Savol {question_num + 1}/10\n\n{question_text}",
        "answers": answers,
        "correct": correct_index
    }


# ============================================================================
# DINAMIK SAVOLLAR GENERATORI - O'ZBEK TARIXI
# ============================================================================

HISTORY_QUESTIONS_DATA = [
    ("Tamerlan kimdir?", ["Hunhuza", "Amir Temur", "Babur", "Shoibonixon"], 1),
    ("Bukhara davlati asosi:", ["1388", "1425", "1501", "1480"], 2),
    ("Amir Temur qaysi shahardan?", ["Samarqand", "Bukhara", "Khiva", "Kokand"], 0),
    ("Davlat o'zbekiston ne vaqt tuzilgan?", ["1925", "1945", "1991", "2000"], 2),
    ("O'zbekiston poytaxti:", ["Samarqand", "Tashkent", "Bukhara", "Khiva"], 1),
    ("Ilkhon davlati qaysi muddat?", ["10-asrda", "13-asrda", "15-asrda", "20-asrda"], 1),
    ("Temurid davlatining asosiy sanoatkori:", ["Temur", "Mirza", "Babur", "Ali Shir Nava'i"], 3),
    ("Xiva xonligi qaysi vaqtga taalluqli?", ["1512", "1600", "1800", "1900"], 0),
    ("O'zbekiston mustaqilligi olingan yil:", ["1989", "1991", "1992", "1993"], 1),
    ("Qipchaq stepi qaysi xanlik taronasi?", ["Bukhara", "Kokand", "Khiva", "Kashghar"], 2),
]

def generate_history_question(question_num: int) -> dict:
    """O'zbek tarihidan savol yaratish"""
    question_text, answers, correct_index = HISTORY_QUESTIONS_DATA[question_num % len(HISTORY_QUESTIONS_DATA)]
    
    return {
        "id": question_num,
        "question": f"❓ Savol {question_num + 1}/10\n\n{question_text}",
        "answers": answers,
        "correct": correct_index
    }


# ============================================================================
# DINAMIK SAVOLLAR GENERATORI - JAHON TARIXI
# ============================================================================

WORLD_HISTORY_QUESTIONS_DATA = [
    ("Qaysi yil Birinchi Jahon Urushi boshlandi?", ["1914", "1915", "1916", "1917"], 0),
    ("Ikkinchi Jahon Urushi yakunlandi:", ["1945", "1946", "1944", "1947"], 0),
    ("Amerika mustaqilligi olingan yil:", ["1775", "1776", "1777", "1778"], 1),
    ("Frantsuz Inqilob yili:", ["1789", "1790", "1791", "1792"], 0),
    ("Qaysi davlat Kolumbni topdi?", ["Ispaniya", "Italiya", "Frantsiya", "Angliya"], 0),
    ("Marko Polo oraliqi:", ["13-asrda", "14-asrda", "15-asrda", "16-asrda"], 0),
    ("Qaysi davlat rub'i va bukit sharafi?", ["Inglaterа", "Frantsiya", "Ispaniya", "Gollandiya"], 0),
    ("Ne'me Inqilob:", ["1760", "1780", "1800", "1850"], 0),
    ("Renessans davri:", ["14-17", "10-13", "18-19", "20-21"], 0),
    ("Qumri sakshisi Kim?", ["Leon", "Rosa", "Maria", "Julia"], 0),
]

def generate_world_history_question(question_num: int) -> dict:
    """Jahon tarihidan savol yaratish"""
    question_text, answers, correct_index = WORLD_HISTORY_QUESTIONS_DATA[question_num % len(WORLD_HISTORY_QUESTIONS_DATA)]
    
    return {
        "id": question_num,
        "question": f"❓ Savol {question_num + 1}/10\n\n{question_text}",
        "answers": answers,
        "correct": correct_index
    }


def generate_test_questions(subject: SubjectEnum, difficulty: DifficultyEnum = DifficultyEnum.MEDIUM) -> List[dict]:
    """Fanning tuziga ko'ra 10 ta savolni yaratish - qiyinlik darajasiga ko'ra"""
    questions = []
    
    if subject == SubjectEnum.MATH:
        if difficulty == DifficultyEnum.EASY:
            # Faqat oson savollar
            for i in range(10):
                questions.append(generate_math_easy(i))
        elif difficulty == DifficultyEnum.HARD:
            # Faqat qiyin savollar
            for i in range(10):
                questions.append(generate_math_hard(i))
        else:  # MEDIUM
            # Aralash: oson + o'rta + qiyin
            for i in range(3):
                questions.append(generate_math_easy(i))
            for i in range(3, 7):
                questions.append(generate_math_medium(i))
            for i in range(7, 10):
                questions.append(generate_math_hard(i))
    
    elif subject == SubjectEnum.ENGLISH:
        indices = list(range(len(ENGLISH_QUESTIONS_DATA)))
        if difficulty == DifficultyEnum.EASY:
            # Birinchi yarmsini tanlash
            indices = indices[:5] + random.sample(indices[5:], 5)
        elif difficulty == DifficultyEnum.HARD:
            # Oxirgi yarmsini tanlash
            indices = random.sample(indices[:5], 5) + indices[5:]
        else:  # MEDIUM
            # Tous shuffled
            random.shuffle(indices)
        
        for i, idx in enumerate(indices[:10]):
            question = generate_english_question(idx)
            question["id"] = i
            questions.append(question)
    
    elif subject == SubjectEnum.UZBEK:
        indices = list(range(len(UZBEK_QUESTIONS_DATA)))
        if difficulty == DifficultyEnum.EASY:
            indices = indices[:5] + random.sample(indices[5:], 5)
        elif difficulty == DifficultyEnum.HARD:
            indices = random.sample(indices[:5], 5) + indices[5:]
        else:
            random.shuffle(indices)
        
        for i, idx in enumerate(indices[:10]):
            question = generate_uzbek_question(idx)
            question["id"] = i
            questions.append(question)
    
    elif subject == SubjectEnum.LITERATURE:
        indices = list(range(len(LITERATURE_QUESTIONS_DATA)))
        if difficulty == DifficultyEnum.EASY:
            indices = indices[:5] + random.sample(indices[5:], 5)
        elif difficulty == DifficultyEnum.HARD:
            indices = random.sample(indices[:5], 5) + indices[5:]
        else:
            random.shuffle(indices)
        
        for i, idx in enumerate(indices[:10]):
            question = generate_literature_question(idx)
            question["id"] = i
            questions.append(question)
    
    elif subject == SubjectEnum.BIOLOGY:
        indices = list(range(len(BIOLOGY_QUESTIONS_DATA)))
        if difficulty == DifficultyEnum.EASY:
            indices = indices[:5] + random.sample(indices[5:], 5)
        elif difficulty == DifficultyEnum.HARD:
            indices = random.sample(indices[:5], 5) + indices[5:]
        else:
            random.shuffle(indices)
        
        for i, idx in enumerate(indices[:10]):
            question = generate_biology_question(idx)
            question["id"] = i
            questions.append(question)
    
    elif subject == SubjectEnum.CHEMISTRY:
        indices = list(range(len(CHEMISTRY_QUESTIONS_DATA)))
        if difficulty == DifficultyEnum.EASY:
            indices = indices[:5] + random.sample(indices[5:], 5)
        elif difficulty == DifficultyEnum.HARD:
            indices = random.sample(indices[:5], 5) + indices[5:]
        else:
            random.shuffle(indices)
        
        for i, idx in enumerate(indices[:10]):
            question = generate_chemistry_question(idx)
            question["id"] = i
            questions.append(question)
    
    elif subject == SubjectEnum.HISTORY:
        indices = list(range(len(HISTORY_QUESTIONS_DATA)))
        if difficulty == DifficultyEnum.EASY:
            indices = indices[:5] + random.sample(indices[5:], 5)
        elif difficulty == DifficultyEnum.HARD:
            indices = random.sample(indices[:5], 5) + indices[5:]
        else:
            random.shuffle(indices)
        
        for i, idx in enumerate(indices[:10]):
            question = generate_history_question(idx)
            question["id"] = i
            questions.append(question)
    
    elif subject == SubjectEnum.WORLD_HISTORY:
        indices = list(range(len(WORLD_HISTORY_QUESTIONS_DATA)))
        if difficulty == DifficultyEnum.EASY:
            indices = indices[:5] + random.sample(indices[5:], 5)
        elif difficulty == DifficultyEnum.HARD:
            indices = random.sample(indices[:5], 5) + indices[5:]
        else:
            random.shuffle(indices)
        
        for i, idx in enumerate(indices[:10]):
            question = generate_world_history_question(idx)
            question["id"] = i
            questions.append(question)
    
    # Javoblarni aralashtirib qo'yish (matematikada allaqachon aralashgan)
    if subject != SubjectEnum.MATH:
        for question in questions:
            answers = question["answers"]
            correct_answer = answers[question["correct"]]
            random.shuffle(answers)
            question["answers"] = answers
            question["correct"] = answers.index(correct_answer)
    
    return questions


# ============================================================================
# FOYDALANUVCHILAR MA'LUMOTLARI OMBORI
# ============================================================================

# Foydalanuvchilar progressini saqlash uchun lug'at
# Struktura: {user_id: {"subject": SubjectEnum, "current_question": int, "correct_answers": int, "questions": list}}
user_sessions: Dict[int, dict] = {}


# ============================================================================
# KLAVIATURALAR
# ============================================================================

def get_main_keyboard() -> ReplyKeyboardMarkup:
    """Asosiy Reply klaviaturasini yaratish"""
    keyboard = [
        [KeyboardButton(text="🎓 Fanni tanlash")],
        [KeyboardButton(text="❓ Yordam")],
        [KeyboardButton(text="👤 Muallif haqida")]
    ]
    return ReplyKeyboardMarkup(
        keyboard=keyboard,
        resize_keyboard=True,
        input_field_placeholder="Harakatni tanlang..."
    )


def get_subjects_keyboard() -> InlineKeyboardMarkup:
    """Fanlarni tanlash uchun Inline klaviaturasini yaratish"""
    buttons = []
    
    for subject_enum, subject_data in SUBJECTS.items():
        callback_data = SubjectCallback(subject=subject_enum)
        buttons.append([
            InlineKeyboardButton(
                text=subject_data["name"],
                callback_data=callback_data.pack()
            )
        ])
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_difficulty_keyboard(subject: SubjectEnum) -> InlineKeyboardMarkup:
    """Qiyinlik darajasini tanlash uchun Inline klaviaturasini yaratish"""
    buttons = [
        [
            InlineKeyboardButton(
                text="🟢 Oson",
                callback_data=DifficultyCallback(subject=subject, difficulty=DifficultyEnum.EASY).pack()
            )
        ],
        [
            InlineKeyboardButton(
                text="🟡 O'rta",
                callback_data=DifficultyCallback(subject=subject, difficulty=DifficultyEnum.MEDIUM).pack()
            )
        ],
        [
            InlineKeyboardButton(
                text="🔴 Qiyin",
                callback_data=DifficultyCallback(subject=subject, difficulty=DifficultyEnum.HARD).pack()
            )
        ]
    ]
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_question_keyboard(question: dict, question_id: int) -> InlineKeyboardMarkup:
    """Savol uchun javob variantlari bilan Inline klaviaturasini yaratish"""
    buttons = []
    
    for idx, answer in enumerate(question["answers"]):
        is_correct = (idx == question["correct"])
        callback_data = QuestionCallback(
            question_id=question_id,
            answer_id=idx,
            is_correct=is_correct
        )
        buttons.append([
            InlineKeyboardButton(
                text=answer,
                callback_data=callback_data.pack()
            )
        ])
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)


# ============================================================================
# BUYRUQLAR ISHLOVCHILARI
# ============================================================================

@dp.message(Command("start"))
async def cmd_start(message: Message):
    """Buyruq /start ishlovchisi - salomlashish va asosiy menyuni ko'rsatish"""
    user = message.from_user
    logger.info(f"📌 /start buyrug'i - Foydalanuvchi: {user.full_name} (ID: {user.id})")
    
    welcome_text = (
        "👋 <b>Ko'p Fanli Test Botiga xush kelibsiz!</b>\n\n"
        "Men sizning turli fanlar bo'yicha bilimingizni tekshirishga yordam beraman.\n"
        "Har bir test 10 ta savoldan iborat.\n\n"
        "Quyidagi fanlardan birini tanlang 👇"
    )
    
    await message.answer(
        welcome_text,
        reply_markup=get_main_keyboard(),
        parse_mode="HTML"
    )


@dp.message(F.text == "🎓 Fanni tanlash")
async def button_select_subject(message: Message):
    """'Fanni tanlash' tugmasi ishlovchisi"""
    user = message.from_user
    logger.info(f"🔘 '🎓 Fanni tanlash' tugmasi bosildi - Foydalanuvchi: {user.full_name} (ID: {user.id})")
    
    await message.answer(
        "📚 <b>Qaysi fanni tanlaysiz?</b>",
        reply_markup=get_subjects_keyboard(),
        parse_mode="HTML"
    )


@dp.message(F.text == "❓ Yordam")
async def button_help(message: Message):
    """'Yordam' tugmasi ishlovchisi"""
    user = message.from_user
    logger.info(f"🔘 '❓ Yordam' tugmasi bosildi - Foydalanuvchi: {user.full_name} (ID: {user.id})")
    
    help_text = (
        "📚 <b>Botdan foydalanish bo'yicha ko'rsatma</b>\n\n"
        "<b>Testni qanday topshirish:</b>\n"
        "1️⃣ '🎓 Fanni tanlash' tugmasini bosing\n"
        "2️⃣ Fanni tanlab, testni boshlang\n"
        "3️⃣ Sizga 10 ta savol beriladi\n"
        "4️⃣ Har bir savol uchun 4 ta javob variantidan birini tanlang\n"
        "5️⃣ Javob tanlaganingizdan keyin to'g'ri yoki noto'g'ri ekanligini ko'rasiz\n"
        "6️⃣ 10-savoldan keyin umumiy natijangizni olasiz\n\n"
        "<b>Mavjud fanlar:</b>\n"
        "📐 Matematika\n"
        "🇬🇧 Ingliz Tili\n"
        "🇺🇿 Ona Tili\n"
        "📚 Adabiyot\n"
        "🧬 Biologiya\n"
        "⚗️ Kimyo\n"
        "📜 O'zbek Tarixi\n"
        "🌍 Jahon Tarixi\n\n"
        "Omad! 🍀"
    )
    
    await message.answer(help_text, parse_mode="HTML")


@dp.message(F.text == "👤 Muallif haqida")
async def button_about(message: Message):
    """'Muallif haqida' tugmasi ishlovchisi"""
    user = message.from_user
    logger.info(f"🔘 '👤 Muallif haqida' tugmasi bosildi - Foydalanuvchi: {user.full_name} (ID: {user.id})")
    
    about_text = (
        "👨‍💻 <b>Bot yaratuvchisi haqida</b>\n\n"
        "Ushbu bot turli fanlar bo'yicha o'rganishga yordam berish "
        "va bilimlarni o'yin shaklida tekshirish uchun yaratilgan.\n\n"
        "<b>Texnologiyalar:</b>\n"
        "• Python 3.x\n"
        "• aiogram 3.24 (Telegram Bot Framework)\n"
        "• Asinxron dasturlash\n\n"
        "<b>Imkoniyatlar:</b>\n"
        "✅ 8 ta turli fan\n"
        "✅ Har safar yangi 10 ta savol\n"
        "✅ Tezkor javob qaytarish\n"
        "✅ Natijalarni hisoblash\n"
        "✅ Qulay interfeys\n\n"
        "Versiya: 3.0 (Ko'p Fanli)\n"
        "Yil: 2026"
    )
    
    await message.answer(about_text, parse_mode="HTML")


# ============================================================================
# FAN TANLASH
# ============================================================================

@dp.callback_query(SubjectCallback.filter())
async def select_subject(callback: CallbackQuery, callback_data: SubjectCallback):
    """Fan tanlash ishlovchisi - qiyinlik darajasini so'rash"""
    user = callback.from_user
    subject = callback_data.subject
    
    logger.info(f"🎓 Fan tanlandi: {subject} - Foydalanuvchi: {user.full_name} (ID: {user.id})")
    
    await callback.answer()
    
    subject_name = SUBJECTS[subject]["name"]
    difficulty_text = (
        f"🎯 <b>{subject_name} tanlandi!</b>\n\n"
        f"📊 <b>Qiyinlik darajasini tanlang:</b>\n\n"
        f"🟢 <b>Oson</b> - Tayyorovchi uchun\n"
        f"🟡 <b>O'rta</b> - Standart darajada\n"
        f"🔴 <b>Qiyin</b> - Chuqur bilim uchun"
    )
    
    keyboard = get_difficulty_keyboard(subject)
    await callback.message.edit_text(difficulty_text, reply_markup=keyboard, parse_mode="HTML")


@dp.callback_query(DifficultyCallback.filter())
async def select_difficulty(callback: CallbackQuery, callback_data: DifficultyCallback):
    """Qiyinlik darajasini tanlash ishlovchisi"""
    user_id = callback.from_user.id
    user = callback.from_user
    subject = callback_data.subject
    difficulty = callback_data.difficulty
    
    logger.info(f"⚡ Qiyinlik tanlandi: {difficulty} ({subject}) - Foydalanuvchi: {user.full_name} (ID: {user.id})")
    
    await callback.answer()
    
    await start_test(callback.message, user_id, subject, difficulty)


# ============================================================================
# TEST LOGIKASI
# ============================================================================

async def start_test(message: Message, user_id: int, subject: SubjectEnum, difficulty: DifficultyEnum = DifficultyEnum.MEDIUM):
    """Foydalanuvchi uchun yangi testni boshlash"""
    user = message.from_user
    
    logger.info(f"🎯 Test boshlandi: {subject} ({difficulty}) - Foydalanuvchi: {user.full_name} (ID: {user.id})")
    
    # Yangi savollar to'plamini yaratish
    questions = generate_test_questions(subject, difficulty)
    
    # Foydalanuvchi sessiyasini boshlash
    user_sessions[user_id] = {
        "subject": subject,
        "current_question": 0,
        "correct_answers": 0,
        "questions": questions
    }
    
    subject_name = SUBJECTS[subject]["name"]
    start_text = (
        f"🎯 <b>Test boshlandi!</b>\n\n"
        f"Mavzu: {subject_name}\n"
        f"Sizga 10 ta savol beriladi.\n"
        f"Taklif etilgan variantlardan to'g'ri javobni tanlang.\n\n"
        f"Omad! 🚀"
    )
    
    await message.reply(start_text, parse_mode="HTML")
    
    # Birinchi savolni yuborish
    await send_question(user_id, 0)


async def send_question(user_id: int, question_id: int):
    """Foydalanuvchiga savolni yuborish"""
    session = user_sessions[user_id]
    question = session["questions"][question_id]
    keyboard = get_question_keyboard(question, question_id)
    
    await bot.send_message(
        chat_id=user_id,
        text=question["question"],
        reply_markup=keyboard
    )


# ============================================================================
# CALLBACK SO'ROVLAR (SAVOLLARGA JAVOBLAR)
# ============================================================================

@dp.callback_query(QuestionCallback.filter())
async def process_answer(callback: CallbackQuery, callback_data: QuestionCallback):
    """Savollarga javoblar ishlovchisi"""
    user_id = callback.from_user.id
    user = callback.from_user
    
    # Faol sessiya borligini tekshirish
    if user_id not in user_sessions:
        await callback.answer(
            "❌ Sessiya tugadi. Testni qaytadan boshlang!",
            show_alert=False
        )
        return
    
    session = user_sessions[user_id]
    
    # Foydalanuvchi joriy savolga javob berayotganini tekshirish
    if callback_data.question_id != session["current_question"]:
        await callback.answer(
            "⚠️ Bu savol allaqachon o'tkazilgan!",
            show_alert=False
        )
        return
    
    # To'g'ri javoblar hisoblagichini yangilash
    current_question = session["questions"][callback_data.question_id]
    if callback_data.is_correct:
        session["correct_answers"] += 1
        alert_text = "✅ To'g'ri! Ajoyib!"
        logger.info(f"✅ To'g'ri javob - Savol {callback_data.question_id + 1}/10 - Foydalanuvchi: {user.full_name} (ID: {user.id})")
    else:
        correct_answer = current_question["answers"][current_question["correct"]]
        alert_text = f"❌ Noto'g'ri!\nTo'g'ri javob: {correct_answer}"
        logger.info(f"❌ Noto'g'ri javob - Savol {callback_data.question_id + 1}/10 - Foydalanuvchi: {user.full_name} (ID: {user.id})")
    
    # Pop-up xabarni ko'rsatish
    await callback.answer(alert_text, show_alert=False)
    
    # Keyingi savolga o'tish
    session["current_question"] += 1
    
    # Yana savollar borligini tekshirish
    if session["current_question"] < 10:
        # Keyingi savolni yuborish
        await send_question(user_id, session["current_question"])
    else:
        # Test tugadi - natijalarni ko'rsatish
        await show_results(user_id)


async def show_results(user_id: int):
    """Test natijalarini ko'rsatish"""
    session = user_sessions[user_id]
    subject = session.get("subject", SubjectEnum.MATH)
    subject_name = SUBJECTS[subject]["name"]
    correct = session["correct_answers"]
    total = 10
    percentage = (correct / total) * 100
    
    # Natijaga qarab xabarni aniqlash
    if percentage == 100:
        emoji = "🏆"
        message = "Ajoyib! Barcha savollarga to'g'ri javob berdingiz!"
        recommendation = "Siz - daho! 🌟"
    elif percentage >= 80:
        emoji = "🎉"
        message = "A'lo! Juda yaxshi natija!"
        recommendation = "Shunday davom eting! 💪"
    elif percentage >= 60:
        emoji = "👍"
        message = "Yaxshi! Yomon emas!"
        recommendation = "Yana bir oz mashq qiling va mukammal bo'ladi! 📚"
    elif percentage >= 40:
        emoji = "📖"
        message = "Yomon emas!"
        recommendation = "Materialni takrorlashni va qayta urinib ko'rishni tavsiya qilaman! 🎯"
    else:
        emoji = "💪"
        message = "Xafa bo'lmang!"
        recommendation = "Mashq sizni kuchli qiladi! Yana urinib ko'ring! 🚀"
    
    results_text = (
        f"{emoji} <b>Test tugadi!</b>\n\n"
        f"Mavzu: {subject_name}\n"
        f"📊 <b>Sizning natijangiz:</b>\n"
        f"To'g'ri javoblar: {correct} / {total}\n"
        f"Foiz: {percentage:.1f}%\n\n"
        f"💬 {message}\n"
        f"{recommendation}\n\n"
        f"Yana urinib ko'rmoqchimisiz? '🎓 Fanni tanlash' tugmasini bosing!"
    )
    
    await bot.send_message(
        chat_id=user_id,
        text=results_text,
        parse_mode="HTML"
    )
    
    # Natijalarni logga yozish
    user_info = await bot.get_chat(user_id)
    logger.info(f"🏁 Test tugadi - Mavzu: {subject} - Natija: {correct}/10 ({percentage:.1f}%) - Foydalanuvchi: {user_info.full_name} (ID: {user_id})")
    
    # Foydalanuvchi sessiyasini o'chirish
    del user_sessions[user_id]


# ============================================================================
# BOTNI ISHGA TUSHIRISH
# ============================================================================

async def main():
    """Botni ishga tushirish uchun asosiy funksiya"""
    logger.info("Bot ishga tushmoqda...")
    
    try:
        # Webhooklarni o'chirish (agar bo'lsa)
        await bot.delete_webhook(drop_pending_updates=True)
        
        # Pollingni boshlash
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"Bot xatosi: {e}")
        raise
    finally:
        await bot.session.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot foydalanuvchi tomonidan to'xtatildi")
    except Exception as e:
        logger.critical(f"Bot ishlatishda kritik xato: {e}")
        print(f"\n❌ Bot ishga tushmadi!")
        print(f"Savol: {e}")
        print(f"\nEchim: .env faylidagi BOT_TOKEN to'g'ri ekanligini tekshiring!")
        print(f"Haqiqiy token olish uchun @BotFather ga /newbot yuboring.")

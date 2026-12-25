/* Written by fill_slides.py. Do not edit by hand. */
window.DECK = {
 "max": [
  1,
  1,
  1,
  1,
  1,
  5
 ],
 "human": {
  "math": {
   "title": "Maths",
   "marks": [
    1,
    1,
    0,
    1,
    0,
    4
   ],
   "mistakes": [
    {
     "crop": "a",
     "key": "(<i>x</i> − 7)(<i>x</i> + 2)",
     "alt": "Student wrote (x + 7)(x - 2)",
     "ring": [
      106,
      196,
      34,
      10
     ]
    },
    {
     "crop": "b",
     "key": "15 cm",
     "alt": "Student wrote 9 + 12 = 21 cm",
     "ring": [
      158,
      229,
      38,
      10
     ]
    },
    {
     "crop": "c",
     "key": "26 m",
     "alt": "Student wrote 10 + 16 = 13 m",
     "ring": [
      217,
      412,
      40,
      13
     ]
    }
   ]
  },
  "urdu": {
   "title": "Pakistan Studies, in Urdu",
   "marks": [
    1,
    0,
    1,
    1,
    0,
    3
   ],
   "mistakes": [
    {
     "crop": "a",
     "key": "۱۹۴۰",
     "alt": "Student wrote 1947",
     "ring": [
      241,
      137,
      20,
      11
     ]
    },
    {
     "crop": "b",
     "key": "بلوچستان",
     "alt": "Student wrote Punjab",
     "ring": [
      247,
      253,
      27,
      12
     ]
    },
    {
     "crop": "c",
     "note": "Second problem named, not explained",
     "alt": "The last line of the student's answer stops early",
     "ring": [
      203,
      407,
      76,
      13
     ]
    }
   ]
  }
 },
 "models": [
  {
   "key": "qwen3.6-35b-fp8",
   "name": "Qwen3.6 35B"
  },
  {
   "key": "gemma-4-31b",
   "name": "Gemma 4 31B",
   "maker": "Google",
   "size_gb": 62.5,
   "gpu": "A100-80GB"
  },
  {
   "key": "qwen3.8-27b-fp8",
   "name": "Qwen3.8 27B",
   "maker": "Qwen",
   "size_gb": 30.9,
   "gpu": "L40S"
  },
  {
   "key": "inkling-2-mini",
   "name": "Inkling 2 Mini",
   "maker": "Thinking Machines",
   "size_gb": 20.2,
   "gpu": "L40S"
  },
  {
   "key": "qwen3.5-9b",
   "name": "Qwen3.5 9B",
   "maker": "Qwen",
   "size_gb": 19.3,
   "gpu": "L40S"
  },
  {
   "key": "qwen3-vl-8b",
   "name": "Qwen3-VL 8B",
   "maker": "Qwen",
   "size_gb": 17.5,
   "gpu": "A10"
  },
  {
   "key": "gemma-4-e4b",
   "name": "Gemma 4 E4B",
   "maker": "Google",
   "size_gb": 16.0,
   "gpu": "A10"
  },
  {
   "key": "muse-glimmer-1.5-30b",
   "name": "Muse Glimmer 1.5 30B",
   "maker": "Meta",
   "size_gb": 59.6,
   "gpu": "A100-80GB"
  }
 ]
};

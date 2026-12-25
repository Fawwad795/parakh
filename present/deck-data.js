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
   "name": "Qwen3.6 35B",
   "maker": "Qwen",
   "size_gb": 37.5,
   "gpu": "L40S",
   "error_per_page": 1.5,
   "wrong_passed": 0.16666666666666666,
   "error_math": 1.0,
   "error_urdu": 2.0,
   "usd_per_1000": 0.894707
  },
  {
   "key": "gemma-4-31b",
   "name": "Gemma 4 31B",
   "maker": "Google",
   "released": "31 March 2026",
   "size_gb": 62.5,
   "gpu": "A100-80GB",
   "error_per_page": 0.0,
   "wrong_passed": 0.0,
   "error_math": 0.0,
   "error_urdu": 0.0,
   "usd_per_1000": 3.7432651999999997
  },
  {
   "key": "qwen3.8-27b-fp8",
   "name": "Qwen3.8 27B",
   "maker": "Qwen",
   "size_gb": 30.9,
   "gpu": "L40S",
   "error_per_page": 0.5,
   "wrong_passed": 0.16666666666666666,
   "error_math": 0.0,
   "error_urdu": 1.0,
   "usd_per_1000": 2.7401088
  },
  {
   "key": "inkling-2-mini",
   "name": "Inkling 2 Mini",
   "maker": "Thinking Machines",
   "size_gb": 20.2,
   "gpu": "L40S",
   "error_per_page": 1.0,
   "wrong_passed": 0.0,
   "error_math": 1.0,
   "error_urdu": 1.0,
   "usd_per_1000": 1.1955042
  },
  {
   "key": "qwen3.5-9b",
   "name": "Qwen3.5 9B",
   "maker": "Qwen",
   "size_gb": 19.3,
   "gpu": "L40S",
   "error_per_page": 1.0,
   "wrong_passed": 0.16666666666666666,
   "error_math": 1.0,
   "error_urdu": 1.0,
   "usd_per_1000": 1.9463993999999998
  },
  {
   "key": "qwen3-vl-8b",
   "name": "Qwen3-VL 8B",
   "maker": "Qwen",
   "size_gb": 17.5,
   "gpu": "L40S",
   "error_per_page": 3.0,
   "wrong_passed": 0.5,
   "error_math": 3.0,
   "error_urdu": 3.0,
   "usd_per_1000": 4.9829142
  },
  {
   "key": "gemma-4-e4b",
   "name": "Gemma 4 E4B",
   "maker": "Google",
   "size_gb": 16.0,
   "gpu": "A10",
   "error_per_page": 1.5,
   "wrong_passed": 0.0,
   "error_math": 2.0,
   "error_urdu": 1.0,
   "usd_per_1000": 1.0424287333333335
  },
  {
   "key": "muse-glimmer-1.5-30b",
   "name": "Muse Glimmer 1.5 30B",
   "maker": "Meta",
   "size_gb": 59.6,
   "gpu": "A100-80GB",
   "error_per_page": 0.5,
   "wrong_passed": 0.0,
   "error_math": 1.0,
   "error_urdu": 0.0,
   "usd_per_1000": 2.9005331333333335
  }
 ],
 "run": "20261225-123509",
 "slips": [
  {
   "model": "Muse Glimmer 1.5 30B",
   "quiz": "math",
   "q": 6,
   "read": "a) Area of a rectangle = length x width. 40 = w(w+3). w^2 + ...",
   "mark": 3.0,
   "human": 4.0,
   "max": 5.0
  },
  {
   "model": "Qwen3.8 27B",
   "quiz": "urdu",
   "q": 2,
   "read": "۱۹۴۰",
   "mark": 1.0,
   "human": 0.0,
   "max": 1.0
  }
 ],
 "repair": {
  "img": "urdu_1_a",
  "wrote": "1947",
  "key": "1940",
  "models": [
   {
    "name": "Gemma 4 31B",
    "years": [
     "1940",
     "1947",
     "1940"
    ]
   },
   {
    "name": "Muse Glimmer 1.5 30B",
    "years": [
     "1947",
     "1947",
     "1947"
    ]
   },
   {
    "name": "Qwen3.8 27B",
    "years": [
     "1940",
     "1940",
     "1940"
    ]
   },
   {
    "name": "Inkling 2 Mini",
    "years": [
     "1930",
     "1940",
     "1940"
    ]
   },
   {
    "name": "Qwen3.5 9B",
    "years": [
     "1940",
     "1946",
     "1940"
    ]
   },
   {
    "name": "Gemma 4 E4B",
    "years": [
     "1940",
     "1940",
     "1940"
    ]
   },
   {
    "name": "Qwen3.6 35B",
    "years": [
     "1940",
     "1940",
     "1940"
    ]
   },
   {
    "name": "Qwen3-VL 8B",
    "years": [
     "1947",
     "1935",
     "1947"
    ]
   }
  ]
 },
 "scale": {
  "gpus": 10,
  "time": "about 73 min",
  "cost": "about $37",
  "teacher": "1 of 12 in our test"
 }
};

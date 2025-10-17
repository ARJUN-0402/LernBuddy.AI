import json
import random
from typing import List, Dict, Any, Optional
from models.quiz_model import Question, QuizCreate, VocabularyItem
import os

class QuizGenerator:
    def __init__(self, data_file: str = "database/sample_data.json"):
        self.data_file = data_file
        self.vocabulary_data = []
        self.grammar_data = []
        self.load_quiz_data()

    def load_quiz_data(self):
        """Load quiz data from JSON file"""
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                self.vocabulary_data = data.get('vocabulary', [])
                self.grammar_data = data.get('grammar', [])
                print(f"Loaded {len(self.vocabulary_data)} vocabulary items and {len(self.grammar_data)} grammar questions")
            else:
                print(f"Warning: {self.data_file} not found. Using default data.")
                self._create_default_data()
        except Exception as e:
            print(f"Error loading quiz data: {e}")
            self._create_default_data()

    def _create_default_data(self):
        """Create default quiz data if file doesn't exist"""
        self.vocabulary_data = [
            {
                "german": "Haus",
                "english": "house",
                "category": "nouns",
                "difficulty": "A1",
                "example": "Das Haus ist groß."
            },
            {
                "german": "gehen",
                "english": "to go",
                "category": "verbs",
                "difficulty": "A1",
                "example": "Ich gehe zur Schule."
            },
            {
                "german": "schön",
                "english": "beautiful",
                "category": "adjectives",
                "difficulty": "A1",
                "example": "Das Kleid ist schön."
            }
        ]

        self.grammar_data = [
            {
                "question": "Complete the sentence: Ich _____ ein Student.",
                "options": ["bin", "bist", "ist", "sind"],
                "correct": "bin",
                "explanation": "Use 'bin' for first person singular with 'sein'",
                "difficulty": "A1",
                "category": "verb_conjugation"
            }
        ]

    def generate_vocabulary_quiz(self, difficulty: str = "A1", category: str = "mixed", num_questions: int = 5) -> List[Question]:
        """Generate vocabulary-based questions"""
        questions = []

        # Filter vocabulary by difficulty and category
        available_words = [
            word for word in self.vocabulary_data
            if word.get('difficulty') == difficulty and
            (category == "mixed" or word.get('category') == category)
        ]

        if len(available_words) < num_questions:
            print(f"Warning: Only {len(available_words)} words available for difficulty {difficulty}, category {category}")

        # Randomly select words
        selected_words = random.sample(available_words, min(num_questions, len(available_words)))

        for word in selected_words:
            # Generate multiple choice question
            question = self._create_vocabulary_question(word)
            if question:
                questions.append(question)

        return questions

    def _create_vocabulary_question(self, word: Dict[str, Any]) -> Optional[Question]:
        """Create a multiple choice question from vocabulary item"""
        try:
            german_word = word.get('german', '')
            english_word = word.get('english', '')

            # Get other options (wrong answers)
            other_words = [
                w for w in self.vocabulary_data
                if w.get('german') != german_word and w.get('english') != english_word
            ]

            wrong_options = random.sample(other_words, min(3, len(other_words)))
            options = [w.get('english', '') for w in wrong_options] + [english_word]
            random.shuffle(options)

            return Question(
                question=f"What does '{german_word}' mean in English?",
                options=options,
                correct_answer=english_word,
                explanation=f"'{german_word}' means '{english_word}' in English.",
                difficulty=word.get('difficulty', 'A1'),
                category="vocabulary",
                points=10
            )
        except Exception as e:
            print(f"Error creating vocabulary question: {e}")
            return None

    def generate_grammar_quiz(self, difficulty: str = "A1", num_questions: int = 5) -> List[Question]:
        """Generate grammar-based questions"""
        questions = []

        # Filter grammar questions by difficulty
        available_questions = [
            q for q in self.grammar_data
            if q.get('difficulty') == difficulty
        ]

        if len(available_questions) < num_questions:
            print(f"Warning: Only {len(available_questions)} grammar questions available for difficulty {difficulty}")

        # Randomly select questions
        selected_questions = random.sample(available_questions, min(num_questions, len(available_questions)))

        for q_data in selected_questions:
            try:
                question = Question(
                    question=q_data.get('question', ''),
                    options=q_data.get('options', []),
                    correct_answer=q_data.get('correct', ''),
                    explanation=q_data.get('explanation', ''),
                    difficulty=q_data.get('difficulty', 'A1'),
                    category="grammar",
                    points=15
                )
                questions.append(question)
            except Exception as e:
                print(f"Error creating grammar question: {e}")

        return questions

    def generate_mixed_quiz(self, difficulty: str = "A1", num_questions: int = 8) -> List[Question]:
        """Generate mixed vocabulary and grammar questions"""
        vocab_questions = int(num_questions * 0.6)  # 60% vocabulary
        grammar_questions = num_questions - vocab_questions  # 40% grammar

        questions = []

        # Generate vocabulary questions
        vocab_qs = self.generate_vocabulary_quiz(difficulty, "mixed", vocab_questions)
        questions.extend(vocab_qs)

        # Generate grammar questions
        grammar_qs = self.generate_grammar_quiz(difficulty, grammar_questions)
        questions.extend(grammar_qs)

        # Shuffle questions
        random.shuffle(questions)

        return questions

    def create_quiz(self, title: str, difficulty: str = "A1", category: str = "mixed",
                   num_questions: int = 8, description: Optional[str] = None) -> QuizCreate:
        """Create a complete quiz"""

        if category == "vocabulary":
            questions = self.generate_vocabulary_quiz(difficulty, "mixed", num_questions)
        elif category == "grammar":
            questions = self.generate_grammar_quiz(difficulty, num_questions)
        else:
            questions = self.generate_mixed_quiz(difficulty, num_questions)

        return QuizCreate(
            title=title,
            description=description or f"Practice {category} at {difficulty} level",
            difficulty=difficulty,
            category=category,
            questions=questions
        )

    def add_vocabulary_item(self, german: str, english: str, category: str,
                          difficulty: str = "A1", example: Optional[str] = None):
        """Add new vocabulary item to the dataset"""
        new_item = {
            "german": german,
            "english": english,
            "category": category,
            "difficulty": difficulty,
            "example": example
        }

        self.vocabulary_data.append(new_item)

        # Save to file
        self._save_quiz_data()

    def add_grammar_question(self, question: str, options: List[str], correct: str,
                           explanation: str, difficulty: str = "A1", category: str = "grammar"):
        """Add new grammar question to the dataset"""
        new_question = {
            "question": question,
            "options": options,
            "correct": correct,
            "explanation": explanation,
            "difficulty": difficulty,
            "category": category
        }

        self.grammar_data.append(new_question)

        # Save to file
        self._save_quiz_data()

    def _save_quiz_data(self):
        """Save quiz data to JSON file"""
        try:
            data = {
                "vocabulary": self.vocabulary_data,
                "grammar": self.grammar_data
            }

            os.makedirs(os.path.dirname(self.data_file), exist_ok=True)
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

            print(f"Saved quiz data to {self.data_file}")
        except Exception as e:
            print(f"Error saving quiz data: {e}")

# Global instance
quiz_generator = QuizGenerator()
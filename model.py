import pandas as pd
import numpy as np
import pickle
import os
from sklearn.neighbors import KNeighborsClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.metrics import classification_report, accuracy_score
from sklearn.preprocessing import LabelEncoder
import re
from difflib import get_close_matches
import warnings
warnings.filterwarnings('ignore')

class SmartGlassesClassifier:
    def __init__(self, model_path='smart_glasses_model.pkl'):
        self.model_path = model_path
        self.vectorizer = None
        self.model = None
        self.label_encoder = LabelEncoder()
        self.commands = None
        self.labels = None
        
    def preprocess_text(self, text):
        """Clean and preprocess text"""
        text = text.lower()
        text = re.sub(r'[^\w\s]', '', text)  # Remove punctuation
        text = re.sub(r'\s+', ' ', text).strip()  # Remove extra spaces
        return text
    
    def load_data(self, csv_path="dataset.csv"):
        """Load and preprocess the dataset"""
        if not os.path.exists(csv_path):
            raise FileNotFoundError(
                f"Training data not found at {csv_path}. The dataset this model "
                "was trained on is not part of this repository. Pass a CSV with "
                "'command' and 'label' columns, or use the committed "
                "smart_glasses_model.pkl, which needs no training data."
            )

        try:
            df = pd.read_csv(csv_path)
            print(f"Dataset loaded: {len(df)} samples")
            
            # Preprocess commands
            df['command'] = df['command'].apply(self.preprocess_text)
            
            self.commands = df['command'].tolist()
            self.labels = df['label'].tolist()
            
            # Encode labels
            self.label_encoder.fit(self.labels)
            
            print("Label distribution:")
            print(df['label'].value_counts().sort_index())
            
            return df
            
        except Exception as e:
            print(f"Error loading dataset: {e}")
            raise
    
    def train(self, df=None, csv_path="dataset.csv"):
        """Train the model with enhanced features"""
        if df is None:
            df = self.load_data(csv_path)
        
        # Create features
        self.vectorizer = TfidfVectorizer(
            ngram_range=(1, 3),  # Use unigrams, bigrams, and trigrams
            min_df=2,  # Ignore terms that appear in less than 2 documents
            max_df=0.9,  # Ignore terms that appear in more than 90% of documents
            stop_words='english',
            sublinear_tf=True  # Use sublinear term frequency scaling
        )
        
        X = self.vectorizer.fit_transform(df['command'])
        y = self.label_encoder.transform(df['label'])
        
        print(f"Vocabulary size: {len(self.vectorizer.vocabulary_)}")
        print(f"Feature matrix shape: {X.shape}")
        
        # Split data for validation
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Find optimal k using cross-validation
        best_score = 0
        best_k = 1
        
        for k in [1, 3, 5, 7]:
            temp_model = KNeighborsClassifier(n_neighbors=k, weights='distance')
            cv_scores = cross_val_score(temp_model, X_train, y_train, cv=5)
            mean_score = np.mean(cv_scores)
            
            if mean_score > best_score:
                best_score = mean_score
                best_k = k
        
        print(f"Optimal k found: {best_k} with CV score: {best_score:.4f}")
        
        # Train final model
        self.model = KNeighborsClassifier(
            n_neighbors=best_k,
            weights='distance',
            metric='cosine'  # Cosine distance works well with TF-IDF
        )
        
        self.model.fit(X_train, y_train)
        
        # Evaluate on test set
        y_pred = self.model.predict(X_test)
        test_accuracy = accuracy_score(y_test, y_pred)
        
        print(f"\nTest Accuracy: {test_accuracy:.4f}")
        print("\nClassification Report:")
        print(classification_report(
            y_test, 
            y_pred, 
            target_names=[str(i) for i in self.label_encoder.classes_]
        ))
        
        # Retrain on full dataset
        self.model.fit(X, y)
        
        # Save the model
        self.save_model()
        
        return test_accuracy
    
    def predict_label(self, user_input):
        """Predict label for user input with fallback mechanism"""
        if self.model is None or self.vectorizer is None:
            if not self.load_trained_model():
                raise RuntimeError(
                    "No intent model is loaded and no training data was found. "
                    "Keep smart_glasses_model.pkl next to the code, or train one "
                    "with: python train.py --csv <your.csv> --retrain"
                )
        
        # Preprocess input
        processed_input = self.preprocess_text(user_input)
        
        # Check for exact match first (fast path)
        if self.commands:
            try:
                exact_match_idx = self.commands.index(processed_input)
                return self.labels[exact_match_idx]
            except ValueError:
                pass
        
        # Try fuzzy matching with higher threshold
        if self.commands:
            matches = get_close_matches(
                processed_input, 
                self.commands, 
                n=1, 
                cutoff=0.5  # Increased cutoff for better accuracy
            )
            if matches:
                processed_input = matches[0]
        
        # Transform and predict
        try:
            encoded = self.vectorizer.transform([processed_input])
            
            # Check if input contains any known features
            if encoded.sum() == 0:
                # Fallback: keyword-based classification
                return self.keyword_fallback(user_input)
            
            prediction = self.model.predict(encoded)[0]
            confidence = self.get_confidence(encoded)
            
            # Apply confidence threshold
            if confidence < 0.3:
                return self.keyword_fallback(user_input)
            
            return self.label_encoder.inverse_transform([prediction])[0]
            
        except Exception as e:
            print(f"Prediction error: {e}")
            return self.keyword_fallback(user_input)
    
    def get_confidence(self, encoded_input):
        """Get prediction confidence"""
        # Never ask for more neighbours than the model was trained on.
        n_neighbors = min(3, self.model.n_samples_fit_)
        distances, indices = self.model.kneighbors(encoded_input, n_neighbors=n_neighbors)
        
        if len(distances[0]) == 0:
            return 0
        
        # Convert distances to similarity scores
        similarities = 1 / (1 + distances[0])
        
        # Return average similarity as confidence
        return np.mean(similarities)
    
    def keyword_fallback(self, text):
        """Fallback classification based on keywords"""
        text = text.lower()
        
        keyword_groups = {
            0: ['describe', 'surround', 'around', 'environment', 'scene', 'area', 'location'],
            1: ['read', 'text', 'sign', 'word', 'document', 'page', 'screen'],
            2: ['identify', 'object', 'item', 'thing', 'what is', 'what are'],
            3: ['detect', 'obstacle', 'block', 'path', 'clear', 'in front', 'ahead']
        }
        
        scores = {0: 0, 1: 0, 2: 0, 3: 0}
        
        for label, keywords in keyword_groups.items():
            for keyword in keywords:
                if keyword in text:
                    scores[label] += 1
        
        # Return label with highest score, or 0 if tie/no keywords
        max_score = max(scores.values())
        if max_score == 0:
            return 0  # Default to description
        
        for label, score in scores.items():
            if score == max_score:
                return label
    
    def save_model(self):
        """Save the trained model"""
        model_data = {
            'vectorizer': self.vectorizer,
            'model': self.model,
            'label_encoder': self.label_encoder,
            'commands': self.commands,
            'labels': self.labels
        }
        
        with open(self.model_path, 'wb') as f:
            pickle.dump(model_data, f)
        
        print(f"Model saved to {self.model_path}")
    
    def load_trained_model(self):
        """Load a trained model. Returns True when a model was loaded."""
        if os.path.exists(self.model_path):
            with open(self.model_path, 'rb') as f:
                model_data = pickle.load(f)
            
            self.vectorizer = model_data['vectorizer']
            self.model = model_data['model']
            self.label_encoder = model_data['label_encoder']
            self.commands = model_data['commands']
            self.labels = model_data['labels']
            
            print(f"Model loaded from {self.model_path}")
            return True

        print("No trained model found.")
        return False


# Initialize and train the model
def initialize_model():
    classifier = SmartGlassesClassifier()
    
    if not os.path.exists('smart_glasses_model.pkl'):
        print("Training new model...")
        classifier.train()
    else:
        print("Loading existing model...")
        classifier.load_trained_model()
    
    return classifier


# Function for chatbot to use
def predict_label(user_input):
    """Wrapper function for chatbot"""
    return classifier.predict_label(user_input)


# Initialize the classifier when module is imported
classifier = None
try:
    classifier = initialize_model()
except Exception as e:
    print(f"Error initializing model: {e}")
    classifier = SmartGlassesClassifier()
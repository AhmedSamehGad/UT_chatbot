from model import SmartGlassesClassifier
import argparse

def main():
    parser = argparse.ArgumentParser(description='Train Smart Glasses Classifier')
    parser.add_argument('--csv', default='dataset.csv', help='Path to CSV dataset')
    parser.add_argument('--retrain', action='store_true', help='Force retrain even if model exists')
    
    args = parser.parse_args()
    
    classifier = SmartGlassesClassifier()

    if args.retrain or not classifier.load_trained_model():
        print("Training model...")
        accuracy = classifier.train(csv_path=args.csv)
        print(f"\nModel training completed with accuracy: {accuracy:.4f}")
    else:
        print("Model already trained and loaded. Use --retrain to force a retrain.")

if __name__ == "__main__":
    main()
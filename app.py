import os
import json
from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
from datetime import datetime
from script_generator import ScriptGenerator
from storage import Storage
from ml_training.model_trainer import train_ml_models
import pandas as pd
from dotenv import load_dotenv

load_dotenv()  # loads .env from project root

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
SESSION_SECRET = os.getenv("SESSION_SECRET", os.urandom(24).hex())

app = Flask(__name__)
CORS(app)

# ensure Flask uses the secret (set after app created)
app.secret_key = SESSION_SECRET
app.config['SECRET_KEY'] = SESSION_SECRET

script_generator = ScriptGenerator()
storage = Storage()

ml_training_status = {'is_training': False, 'progress': 0}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/chat', methods=['POST'])
def chat():
    try:
        data = request.json
        user_message = data.get('message', '')
        conversation_id = data.get('conversation_id', None)
        genre = data.get('genre', 'general')
        feature_type = data.get('feature_type', 'dialogue')
        
        if not user_message:
            return jsonify({'error': 'Message is required'}), 400
        
        response = script_generator.generate_response(
            user_message=user_message,
            genre=genre,
            feature_type=feature_type,
            conversation_id=conversation_id
        )
        
        conversation_data = {
            'conversation_id': response['conversation_id'],
            'user_message': user_message,
            'ai_response': response['response'],
            'timestamp': datetime.now().isoformat(),
            'genre': genre,
            'feature_type': feature_type
        }
        
        storage.save_conversation(conversation_data)
        
        return jsonify(response)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/history', methods=['GET'])
def get_history():
    try:
        conversation_id = request.args.get('conversation_id')
        if conversation_id:
            history = storage.get_conversation_history(conversation_id)
        else:
            history = storage.get_all_conversations()
        return jsonify({'history': history})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/export', methods=['POST'])
def export_script():
    try:
        data = request.json
        script_content = data.get('script_content', '')
        title = data.get('title', 'Untitled Script')
        
        if not script_content:
            return jsonify({'error': 'Script content is required'}), 400
        
        file_path = storage.save_script(title, script_content)
        
        return send_file(
            file_path,
            as_attachment=True,
            download_name=f"{title}.txt"
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/new-conversation', methods=['POST'])
def new_conversation():
    try:
        conversation_id = script_generator.create_new_conversation()
        return jsonify({'conversation_id': conversation_id})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/ml-dashboard')
def ml_dashboard():
    return render_template('ml_dashboard.html')

@app.route('/api/ml/dataset-stats', methods=['GET'])
def get_dataset_stats():
    try:
        df = pd.read_csv('data/datasets/movies_dataset.csv')
        
        genre_dist = df['genre'].value_counts().to_dict()
        year_dist = df.groupby('year').size().to_dict()
        
        stats = {
            'total_movies': len(df),
            'genres': list(df['genre'].unique()),
            'genre_distribution': genre_dist,
            'year_distribution': year_dist,
            'rating_stats': {
                'mean': float(df['rating'].mean()),
                'median': float(df['rating'].median()),
                'min': float(df['rating'].min()),
                'max': float(df['rating'].max()),
                'std': float(df['rating'].std())
            },
            'budget_stats': {
                'mean': float(df['budget'].mean()),
                'median': float(df['budget'].median()),
                'total': float(df['budget'].sum())
            },
            'revenue_stats': {
                'mean': float(df['revenue'].mean()),
                'median': float(df['revenue'].median()),
                'total': float(df['revenue'].sum())
            },
            'year_range': {
                'min': int(df['year'].min()),
                'max': int(df['year'].max())
            },
            'top_directors': df['director'].value_counts().head(10).to_dict(),
            'top_production_companies': df['production_company'].value_counts().head(10).to_dict()
        }
        
        return jsonify(stats)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ml/train', methods=['POST'])
def train_model():
    global ml_training_status
    try:
        if ml_training_status['is_training']:
            return jsonify({'error': 'Training already in progress'}), 400
        
        ml_training_status['is_training'] = True
        ml_training_status['progress'] = 0
        
        results = train_ml_models()
        
        ml_training_status['is_training'] = False
        ml_training_status['progress'] = 100
        
        return jsonify(results)
    except Exception as e:
        ml_training_status['is_training'] = False
        return jsonify({'error': str(e)}), 500

@app.route('/api/ml/results', methods=['GET'])
def get_ml_results():
    try:
        results_path = 'data/ml_results/training_results.json'
        if not os.path.exists(results_path):
            return jsonify({'error': 'No training results found. Please train the model first.'}), 404
        
        with open(results_path, 'r') as f:
            results = json.load(f)
        
        return jsonify(results)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ml/training-status', methods=['GET'])
def get_training_status():
    return jsonify(ml_training_status)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
import os

class MovieDatasetGenerator:
    def __init__(self):
        self.genres = [
            'Action', 'Adventure', 'Animation', 'Comedy', 'Crime', 'Documentary',
            'Drama', 'Family', 'Fantasy', 'Horror', 'Mystery', 'Romance',
            'Sci-Fi', 'Thriller', 'War', 'Western'
        ]
        
        self.directors = [
            'Christopher Nolan', 'Steven Spielberg', 'Martin Scorsese', 'Quentin Tarantino',
            'James Cameron', 'Ridley Scott', 'Peter Jackson', 'Denis Villeneuve',
            'Greta Gerwig', 'Ava DuVernay', 'Wes Anderson', 'Guillermo del Toro',
            'Jordan Peele', 'Bong Joon-ho', 'Alfonso Cuarón', 'David Fincher'
        ]
        
        self.production_companies = [
            'Warner Bros.', 'Universal Pictures', 'Paramount Pictures', '20th Century Fox',
            'Columbia Pictures', 'Walt Disney Pictures', 'Marvel Studios', 'A24',
            'Lionsgate', 'Sony Pictures', 'New Line Cinema', 'Legendary Pictures'
        ]
        
        self.rating_categories = ['G', 'PG', 'PG-13', 'R', 'NC-17', 'Not Rated']
        
    def generate_title(self, genre):
        prefixes = ['The', 'The Last', 'The First', 'The Secret', 'The Lost', 'The Hidden']
        nouns_by_genre = {
            'Action': ['Strike', 'Warrior', 'Hunter', 'Mission', 'Vendetta', 'Impact'],
            'Drama': ['Story', 'Journey', 'Life', 'Days', 'Truth', 'Silence'],
            'Comedy': ['Adventures', 'Misadventures', 'Tales', 'Chronicles', 'Escapades'],
            'Horror': ['Nightmare', 'Terror', 'Darkness', 'Evil', 'Haunting', 'Shadows'],
            'Sci-Fi': ['Odyssey', 'Frontier', 'Arrival', 'Discovery', 'Nexus', 'Horizon'],
            'Romance': ['Love', 'Heart', 'Forever', 'Promise', 'Desire', 'Destiny']
        }
        
        genre_key = genre if genre in nouns_by_genre else 'Drama'
        noun = random.choice(nouns_by_genre[genre_key])
        
        if random.random() > 0.5:
            return f"{random.choice(prefixes)} {noun}"
        else:
            return noun
    
    def generate_dataset(self, num_movies=4000):
        data = []
        
        for i in range(num_movies):
            genre = random.choice(self.genres)
            secondary_genre = random.choice([g for g in self.genres if g != genre])
            
            title = self.generate_title(genre)
            year = random.randint(1990, 2024)
            
            base_rating = 5.0
            if genre in ['Drama', 'Thriller']:
                base_rating += random.uniform(0, 3)
            elif genre in ['Action', 'Sci-Fi']:
                base_rating += random.uniform(0, 2.5)
            else:
                base_rating += random.uniform(0, 2)
            
            rating = round(min(10.0, max(1.0, base_rating + random.gauss(0, 0.8))), 1)
            
            runtime = int(random.gauss(110, 20))
            runtime = max(70, min(180, runtime))
            
            budget = random.randint(1000000, 250000000)
            revenue_multiplier = (rating / 5.0) * random.uniform(0.5, 4.0)
            revenue = int(budget * revenue_multiplier)
            
            votes = int(random.gauss(50000, 30000))
            votes = max(100, min(200000, votes))
            
            director = random.choice(self.directors)
            production_company = random.choice(self.production_companies)
            rating_category = random.choice(self.rating_categories)
            
            release_date = datetime(year, random.randint(1, 12), random.randint(1, 28))
            
            popularity_score = (rating * 10) + (votes / 1000) + random.gauss(50, 15)
            popularity_score = round(max(0, min(100, popularity_score)), 2)
            
            movie = {
                'id': i + 1,
                'title': f"{title} ({year})",
                'genre': genre,
                'secondary_genre': secondary_genre,
                'year': year,
                'rating': rating,
                'runtime': runtime,
                'budget': budget,
                'revenue': revenue,
                'votes': votes,
                'director': director,
                'production_company': production_company,
                'rating_category': rating_category,
                'release_date': release_date.strftime('%Y-%m-%d'),
                'popularity_score': popularity_score
            }
            
            data.append(movie)
        
        df = pd.DataFrame(data)
        return df
    
    def save_dataset(self, df, filepath='data/datasets/movies_dataset.csv'):
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        df.to_csv(filepath, index=False)
        return filepath

def generate_and_save_dataset():
    generator = MovieDatasetGenerator()
    df = generator.generate_dataset(4500)
    filepath = generator.save_dataset(df)
    print(f"Generated {len(df)} movies")
    print(f"Saved to {filepath}")
    return df

if __name__ == '__main__':
    generate_and_save_dataset()

import pandas as pd
import numpy as np

# Save locations, which is relative to current directory

location_movies = "data/movies.csv"
location_ratings = "data/ratings.csv"

location_disney_output = "data/disney_matrix.csv"
location_pixar_output = "data/pixar_matrix.csv"

# put code below

known_movies_pixar = {'Toy Story',
                      'Toy Story 2',
                      'Toy Story 3',
                      'A Bug\'s Life',
                      'Monsters, Inc.',
                      'Finding Nemo',
                      'The Incredibles',
                      'The Incredibles 2',
                      'Cars',
                      'Cars 2',
                      'Cars 3',
                      'Ratatouille',
                      'WALL-E',
                      'Up',
                      'Brave',
                      'Monsters University',
                      'Inside Out',
                      'The Good Dinosaur',
                      'Finding Dory',
                      'Coco'}
known_movies_disney = {'Snow White and the Seven Dwarfs',
                       'Pinocchio',
                       'Fantasia',
                       'Dumbo',
                       'Bambi',
                       'Saludos Amigos',
                       'Three Caballeros, The',
                       'Make Mine Music',
                       'Fun and Fancy Free',
                       'Melody Time',
                       'Cinderella',
                       'Alice in Wonderland',
                       'Peter Pan',
                       'Lady and the Tramp',
                       'Sleeping Beauty',
                       '101 Dalmatians (One Hundred and One Dalmatians)',
                       'The Sword in the Stone, The',
                       'The Jungle Book',
                       'Aristocats, The',
                       'Robin Hood',
                       'Many Adventures of Winnie the Pooh, The',
                       'Rescuers, The',
                       'The Fox and the Hound, The',
                       'Black Cauldron, The',
                       'Great Mouse Detective, The',
                       'Oliver & Company',
                       'Little Mermaid, The',
                       'Rescuers Down Under, The',
                       'Beauty and the Beast',
                       'Aladdin',
                       'Lion King, The',
                       'Pocahontas',
                       'Hunchback of Notre Dame, The',
                       'Hercules',
                       'Mulan',
                       'Tarzan',
                       'Fantasia 2000',
                       'Dinosaur',
                       "Emperor's New Groove, The",
                       'Atlantis: The Lost Empire',
                       'Lilo & Stitch',
                       'Treasure Planet',
                       'Brother Bear',
                       'Home on the Range',
                       'Chicken Little',
                       'Meet the Robinsons',
                       'Bolt',
                       'Princess and the Frog, The',
                       'Tangled',
                       'Winnie the Pooh',
                       'Wreck-It Ralph',
                       'Frozen',
                       'Big Hero 6',
                       'Zootopia',
                       'Moana'
}

raw_movies = pd.read_csv(location_movies)
raw_ratings = pd.read_csv(location_ratings)

def filter_movies(raw_movie_list, known_movies):
    new_movie_list = {} #building new lists ot ensure no extraneous movies are included
    raw_movie_list['title'] = raw_movie_list['title'].str.replace(r'\s*\(\d{4}\).*', '', regex=True)
    for index, row in raw_movie_list.iterrows():
        if row['title'] in known_movies:
            new_movie_list[row['title']] = row['movieId']
    return new_movie_list


pixar_movies = filter_movies(raw_movies, known_movies_pixar)
disney_movies = filter_movies(raw_movies, known_movies_disney)
pixar_and_disney_ids = set(pixar_movies.values()) | set(disney_movies.values())
raw_ratings_with_only_pixar_and_disney_movies = raw_ratings[raw_ratings['movieId'].isin(pixar_and_disney_ids)]

user_counts = raw_ratings_with_only_pixar_and_disney_movies.groupby('userId')['movieId'].count()
effective_users = user_counts[user_counts >= 4].index
filtered_ratings = raw_ratings_with_only_pixar_and_disney_movies[raw_ratings_with_only_pixar_and_disney_movies['userId'].isin(effective_users)]

ratings_pixar = filtered_ratings[filtered_ratings['movieId'].isin(pixar_movies.values())]
ratings_disney = filtered_ratings[filtered_ratings['movieId'].isin(disney_movies.values())]

pixar_ratings = ratings_pixar.copy()
disney_ratings = ratings_disney.copy()
pixar_ratings['title'] = pixar_ratings['movieId'].map({v: k for k, v in pixar_movies.items()})
disney_ratings['title'] = disney_ratings['movieId'].map({v: k for k, v in disney_movies.items()})
pixar_matrix = pixar_ratings.pivot_table(index='userId', columns='title', values='rating')
disney_matrix = disney_ratings.pivot_table(index='userId', columns='title', values='rating')

pixar_user_means = pixar_matrix.mean(axis=1)
disney_user_means = disney_matrix.mean(axis=1)

pixar_matrix_norm = pixar_matrix.subtract(pixar_user_means, axis=0)
disney_matrix_norm = disney_matrix.subtract(disney_user_means, axis=0)

pixar_matrix_norm = pixar_matrix_norm.fillna(0)
disney_matrix_norm = disney_matrix_norm.fillna(0)
# Note: unrated movies are treated as +-0 relative to their own average, which might be a problem

pixar_matrix_norm.to_csv(location_pixar_output)
disney_matrix_norm.to_csv(location_disney_output)

exit(1)

## TO READ matrices
## pixar_matrix = pd.read_csv('pixar_matrix_normalized.csv', index_col=0)
## disney_matrix = pd.read_csv('disney_matrix_normalized.csv', index_col=0)
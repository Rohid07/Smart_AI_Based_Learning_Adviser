import pandas as pd 
import numpy as np
from sklearn.metrics.pairwise import linear_kernel , cosine_similarity


from database.user_data import get_user_progress_vector



def getCossineSimilarity(data):

    vectors = np.array(data["vector"].tolist())  
    print("Cosine Similarity input vector shape: ", vectors.shape)

    cosine_sim = cosine_similarity(vectors, vectors)
    return cosine_sim


def get_similar_users(username , cos_sim, data, reverse_index):

    indx = reverse_index[username]

    print("Index " , indx)

    similar_users = list(enumerate(cos_sim[indx]))

    print("Similar_users : ", similar_users)

    similar_users = sorted(similar_users ,key = lambda x : x[1], reverse=True)

    similar_users = similar_users[0:11]

    user_indices = []
    user_score = []

    for (i,j) in similar_users:
        user_indices.append(i)
        user_score.append(j)

    print("User Indeices : ",user_indices)

    return pd.DataFrame({
         "similar_users" : list(data["username"].iloc[user_indices]),
         "score" : user_score,
         "vector" :  list(data["vector"].iloc[user_indices]),
    })


def getRecommendation(username):
    print("Trying to get recommendation for the user:", username)

    data, topics_df = get_user_progress_vector()
    data = data.reset_index(drop=True)
    print("Retrieved dataset:", data)

    if username not in data["username"].values:
        print("Username not found.")
        return pd.DataFrame(columns=["Course", "Title"])

    reverse_index = pd.Series(data.index, index=data["username"])
    cos_sim = getCossineSimilarity(data)

    similar_users = get_similar_users(username, cos_sim, data, reverse_index)
    print("Similar users:", similar_users)

    user_row = similar_users[similar_users["similar_users"] == username]
    user_vec = user_row["vector"].iloc[0]  # Get the vector
    print("User vector:", user_vec)

    if not user_vec or sum(user_vec) < 100:
        print("Very less interaction. So no recommendation.")
        raise Exception("⚠️ Less course interaction found. Please explore some courses and update your progress.")






    similar_users = similar_users[similar_users["similar_users"] != username].reset_index(drop=True)

    recommendations = []

    for i in range(len(similar_users)):
        other_vec = similar_users.iloc[i]["vector"]
        for j in range(len(user_vec)):
            # Recommend topics where similar user has higher score, and user has not reached threshold
            if other_vec[j] > user_vec[j] and user_vec[j] < 50:
                course_info = topics_df.iloc[j].to_dict()
                if course_info not in recommendations:  # Avoid duplicates
                    recommendations.append(course_info)

                    if(len(recommendations) == 10):
                        break
        
        if(len(recommendations) == 10):
            break

    return pd.DataFrame(recommendations)

    




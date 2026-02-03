# Machine Learning Fundamentals

## What is Machine Learning?
Machine Learning (ML) is a subset of artificial intelligence that enables systems to learn and improve from experience without being explicitly programmed. It focuses on the development of computer programs that can access data and use it to learn for themselves.

## Types of Machine Learning

### 1. Supervised Learning
In supervised learning, the algorithm learns from labeled training data. The model is trained on input-output pairs and learns to predict outputs for new inputs.

**Common Algorithms:**
- Linear Regression
- Logistic Regression
- Decision Trees
- Random Forests
- Support Vector Machines (SVM)
- Neural Networks

**Use Cases:**
- Image classification
- Spam detection
- Price prediction
- Medical diagnosis

### 2. Unsupervised Learning
Unsupervised learning works with unlabeled data. The algorithm tries to find patterns and structures in the data without predefined labels.

**Common Algorithms:**
- K-Means Clustering
- Hierarchical Clustering
- Principal Component Analysis (PCA)
- Autoencoders

**Use Cases:**
- Customer segmentation
- Anomaly detection
- Dimensionality reduction
- Market basket analysis

### 3. Reinforcement Learning
Reinforcement learning involves an agent learning to make decisions by taking actions in an environment to maximize cumulative reward.

**Common Algorithms:**
- Q-Learning
- Deep Q-Networks (DQN)
- Policy Gradients
- Actor-Critic methods

**Use Cases:**
- Game playing (AlphaGo, Chess)
- Robotics
- Autonomous vehicles
- Resource management

## Key Concepts

### Training and Testing
- **Training Data**: Data used to train the model
- **Testing Data**: Data used to evaluate model performance
- **Validation Data**: Data used to tune hyperparameters

It's common to split data into 70-80% training and 20-30% testing.

### Overfitting and Underfitting
- **Overfitting**: Model performs well on training data but poorly on new data
- **Underfitting**: Model performs poorly on both training and testing data
- **Solution**: Use regularization, cross-validation, and appropriate model complexity

### Feature Engineering
Feature engineering is the process of creating new features or transforming existing ones to improve model performance:
- Normalization/Standardization
- One-hot encoding for categorical variables
- Feature selection
- Dimensionality reduction

### Model Evaluation Metrics

**Classification Metrics:**
- Accuracy: Percentage of correct predictions
- Precision: True positives / (True positives + False positives)
- Recall: True positives / (True positives + False negatives)
- F1 Score: Harmonic mean of precision and recall
- ROC-AUC: Area under the receiver operating characteristic curve

**Regression Metrics:**
- Mean Squared Error (MSE)
- Root Mean Squared Error (RMSE)
- Mean Absolute Error (MAE)
- R-squared (R²)

## Popular ML Libraries in Python

### Scikit-learn
Scikit-learn is the most popular library for traditional machine learning:
```python
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split

# Split data
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)

# Train model
model = LinearRegression()
model.fit(X_train, y_train)

# Make predictions
predictions = model.predict(X_test)
```

### TensorFlow and PyTorch
For deep learning:
```python
import tensorflow as tf
from tensorflow import keras

model = keras.Sequential([
    keras.layers.Dense(64, activation='relu'),
    keras.layers.Dense(10, activation='softmax')
])

model.compile(optimizer='adam', loss='categorical_crossentropy')
model.fit(X_train, y_train, epochs=10)
```

### Pandas and NumPy
For data manipulation:
```python
import pandas as pd
import numpy as np

df = pd.read_csv('data.csv')
X = df.drop('target', axis=1).values
y = df['target'].values
```

## Machine Learning Workflow

1. **Define the Problem**: Understand what you're trying to predict or classify
2. **Collect Data**: Gather relevant, high-quality data
3. **Explore Data**: Analyze data distribution, correlations, and anomalies
4. **Preprocess Data**: Clean, normalize, and transform data
5. **Feature Engineering**: Create meaningful features
6. **Select Model**: Choose appropriate algorithm(s)
7. **Train Model**: Fit the model to training data
8. **Evaluate**: Assess model performance on test data
9. **Tune Hyperparameters**: Optimize model configuration
10. **Deploy**: Put model into production
11. **Monitor**: Track model performance over time

## Best Practices

- Always split your data before any preprocessing
- Use cross-validation for more robust evaluation
- Start with simple models before trying complex ones
- Document your experiments and results
- Version control your code and data
- Monitor for data drift in production
- Regularly retrain models with new data

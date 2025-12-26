from stable_baselines3 import PPO
from env import EthicalDisasterEnv
import os

def train_agent():
    env = EthicalDisasterEnv()
    
    model = PPO("MlpPolicy", env, verbose=1, 
                learning_rate=0.0003,
                n_steps=2048,
                batch_size=64,
                n_epochs=10,
                gamma=0.99)
    
    print("Training Ethical RL Agent...")
    model.learn(total_timesteps=10000)
    
    model_path = os.path.join(os.path.dirname(__file__), "disaster_agent_model")
    model.save(model_path)
    print(f"Model saved to {model_path}")
    return model

if __name__ == "__main__":
    train_agent()

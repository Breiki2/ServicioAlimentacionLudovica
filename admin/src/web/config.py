import os

class Config:
    SECRET_KEY = os.environ.get('CSECRET_KEY', 'mysecretkey')
    TESTING = False
    SESSION_TYPE = 'filesystem'

class DevelopentConfig(Config):
    TESTING= True    


class ProductionConfig(Config) :
    pass

class TestingConfig(Config) :
    TESTING = True

config = {
    'development': DevelopentConfig, 
    'production': ProductionConfig,
    'testing' : TestingConfig
}
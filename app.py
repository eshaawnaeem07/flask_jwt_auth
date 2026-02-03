from flask import Flask, request
from flask_sqlalchemy import SQLAlchemy
from flask_restful import Api, Resource
from flask_jwt_extended import JWTManager, create_access_token, get_jwt_identity, jwt_required

app = Flask(__name__)

# Secret key
app.config["JWT_SECRET_KEY"] = "super-secret-key"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///data.db"

db = SQLAlchemy(app)  # Initialize SQLAlchemy
api = Api(app)
jwt = JWTManager(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(80), nullable=False)

with app.app_context():
 db.create_all()

class UserReg(Resource):
    def post(self):
        data = request.get_json()
        username = data.get("username")
        password = data.get("password")
        if not username or not password:
            return {"message": "Missing username and password"}, 400
        
        if User.query.filter_by(username=username).first():
            return {"message": "User already exists"}, 400
        
        if len(password) < 6:
            return {"message": "Password must be at least 6 characters long"}, 400
        
        new_user = User(username=username, password=password)
        db.session.add(new_user)
        db.session.commit()
        return {"message": "User created successfully"}, 201
api.add_resource(UserReg, "/register")

class UserLogin(Resource):
    def post(self):
        data = request.get_json()
        username = data.get("username")
        password = data.get("password")
        
        user = User.query.filter_by(username=username, password=password).first()
        if user and user.password == password:
            access_token = create_access_token(identity=str(user.id))  # Replace with actual token generation logic
            return {"message": "Login successful", "access_token": access_token}, 200
        
        return {"message": "Invalid credentials"}, 401
api.add_resource(UserLogin, "/login")

class ProtectedResource(Resource):
    @jwt_required()  #Used a middleware to protect this route
    def get(self):
        current_user = get_jwt_identity()
        return {"message": f"Hello user {current_user}, You accessed the protected resource"}, 200

api.add_resource(ProtectedResource, "/secure")

if __name__ == "__main__":
    app.run(debug=True)

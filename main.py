from database import ENGINE , create_tables
from user_profile import Users , Login , Signup , Posts , Blog , Comments , CommentsCreate , hash_password , verify_password , UpdatePost , datetime
from jwt import encoded_token , decoded_token 
from fastapi import FastAPI , Depends , status , HTTPException , Header , Request
from sqlmodel import Session , select
import time

app = FastAPI()

def get_session():
    with Session(ENGINE) as session:
        yield session

def verify_token(token : str = Header(...)):
     decoded = decoded_token(token)
     return decoded

@app.on_event("startup")
def startup():
     create_tables()


@app.middleware("http")
async def log_request(request: Request , call_next):
     start_time = time.time()
     response = await(call_next(request))
     process_time = time.time() - start_time
     print(f"[{request.method}] {request.url.path} - {process_time:.2f}s.")

     return response

## Signup API
## This API create a signup account for users.

@app.post("/signup" , status_code=status.HTTP_201_CREATED)
def signup(user : Signup , session : Session = Depends(get_session)):
     query = select(Users).where(Users.email == user.email)
     result = session.exec(query).first()
     
     if result:
          raise HTTPException(status_code=status.HTTP_409_CONFLICT , detail="Already account exist!")
     
     db_user = Users(
          name = user.name,
          father_name = user.father_name,
          age = user.age,
          email = user.email,
          password = hash_password(user.password)
     )
     session.add(db_user)
     session.commit()
     session.refresh(db_user)
     return{"message" : "Successfully account created"}

## This API login of the valid users.

@app.post("/login" , status_code=status.HTTP_200_OK)
def login(user : Login , session : Session = Depends(get_session)):
     query = select(Users).where(Users.email == user.email)
     result = session.exec(query).first()

     if not result:
          raise HTTPException(status_code=status.HTTP_404_NOT_FOUND , detail="Invalid email or password")

     
     if not verify_password(user.password , result.password):
          raise HTTPException(status_code=status.HTTP_404_NOT_FOUND , detail = "Invalid email or password")

     token = encoded_token({"id" : result.id , "email" : result.email , "name" : result.name})
     return{"message" : "Successfully Login!",
            "token" : token}

#
@app.get("/accounts" , status_code = status.HTTP_200_OK)
def accounts(session : Session = Depends(get_session)):
     query = select(Users)
     result = session.exec(query).all()

     return{"Account" : result}

@app.get("/get_account/{email}" , status_code=status.HTTP_200_OK)
def get_account(email : str , session : Session = Depends(get_session)):
     query = select(Users)
     result = session.exec(query.where(Users.email == email)).first()

     if not result:
          raise HTTPException(status_code=status.HTTP_404_NOT_FOUND , detail="User not found!")
     return {"account" : result}

@app.post("/create_post" , status_code=status.HTTP_201_CREATED)
def create_post(post : Blog , session : Session = Depends(get_session) , user : dict = Depends(verify_token)):

     user_post = Posts(
          title = post.title,
          content = post.content,
          user_id = user["id"],
          name = user["name"]
     )

     session.add(user_post)
     session.commit()
     session.refresh(user_post)
     return{"message" : f"{user_post.name} new post Created!"}

@app.get("/get_your_post" , status_code=status.HTTP_200_OK)
def get_post(session : Session = Depends(get_session) , user_id : dict = Depends(verify_token)):
     
     query = select(Posts)
     statement = session.exec(query.where(Posts.user_id == user_id["id"])).all()

     if not statement:
          raise HTTPException(status_code=status.HTTP_404_NOT_FOUND , detail="Post Not Found!")
     
     return{"Post" : statement}

@app.get("/get_single_post" , status_code=status.HTTP_200_OK)
def get_single_post(post_id : int , session : Session = Depends(get_session) , id : dict = Depends(verify_token)):
     query = select(Posts)
     result = session.exec(query.where(Posts.id == post_id)).first()

     if not result:
          raise HTTPException(status_code=status.HTTP_404_NOT_FOUND , detail="Post Not Found!")
     
     return{"Post" : result}

@app.get("/get_all_posts" , status_code=status.HTTP_200_OK)
def get_all_posts(session : Session = Depends(get_session)):
     query = select(Posts)
     result = session.exec(query).all()

     if not result:
          raise HTTPException(status_code=status.HTTP_404_NOT_FOUND , detail="Posts Not Found!")
     
     output : dict[list] = [{"id" : r.id , "name" : r.name , "title" : r.title , "content" : r.content} for r in result]
     return{"Posts" : output}

@app.put("/update_post" , status_code = status.HTTP_200_OK)
def update_post(post_id : int , update_data : UpdatePost, session : Session = Depends(get_session) , user_data : dict = Depends(verify_token)):
     query = select(Posts)
     result = session.exec(query.where(Posts.user_id == user_data["id"] , Posts.id == post_id)).first()

     if not result:
          raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED , detail="You cannot update the other people post") 

     result.title = update_data.title or result.title
     result.content = update_data.content or result.content
     result.updated_at = datetime.now()
     session.commit()
     session.refresh(result)
     return{"Updated" : result}


@app.delete("/post_delete" , status_code=status.HTTP_200_OK)
def post_delete(post_id : int , session : Session  = Depends(get_session) , user : dict = Depends(verify_token)):
     query = select(Posts)
     result = session.exec(query.where(Posts.user_id == user["id"] , Posts.id == post_id)).first()

     if not result:
          raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED , detail = "You cannot delete this post!")
     
     comments = session.exec(select(Comments).where(Comments.post_id == post_id)).all()
     for comment in comments:
          session.delete(comment)

     session.delete(result)
     session.commit()
     return{"message" : "Successfully post deleted"}

@app.post("/send_comment")
def send_comment(comment_data : CommentsCreate , session : Session = Depends(get_session) , user : dict = Depends(verify_token)):
     query = select(Posts)
     result = session.exec(query.where(Posts.id == comment_data.post_id)).first()

     if not result:
          raise HTTPException(status_code=status.HTTP_404_NOT_FOUND , detail="Post not found!")
     
     review = Comments(
          post_id = comment_data.post_id,
          comment = comment_data.comment,
          user_id = user["id"],
          name = user["name"]
     )

     session.add(review)
     session.commit()
     session.refresh(review)

     return{"Notification" : f"{user['name']} added a new comment on post."}

@app.get("/get_comment/{post_id}" , status_code=status.HTTP_200_OK)
def see_comments(post_id : int , session : Session = Depends(get_session) , verify_token : dict = Depends(verify_token)):
     query = select(Comments)
     result = session.exec(query.where(Comments.post_id == post_id)).all()

     if not result:
          raise HTTPException(status_code=status.HTTP_404_NOT_FOUND , detail = " No comments")
     
     formatted_comments : list[dict] = [{"name" : r.name , "comment" : r.comment} for r in result]
     return{"Comments" : formatted_comments}
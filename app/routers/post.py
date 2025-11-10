from typing import List, Optional
from fastapi import  Response, status, HTTPException, Depends, APIRouter
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app import models, schemas, oauth2


router = APIRouter(
    prefix="/posts",
    tags=["Posts"]
)

#API METHOD FOR THE CRUD OPERATIONS
#These following codes is only for The Posts table

# @router.get("/", response_model=List[schemas.Post])
@router.get("/", response_model=List[schemas.PostVotesOut])
def get_posts(db: Session = Depends(get_db),
              current_user: int = Depends(oauth2.get_current_user),
              limit: int = 20, skip: int = 0, search: Optional[str] = ""):
    # cursor.execute("""SELECT * FROM posts""")
    # posts = cursor.fetchall()

    # Using the SQLAlchemy ORM
    # posts = db.query(models.Post).filter(models.Post.owner_id == current_user.id).all()

    #This query return all posts and possible to filter them by limit, skip and search with keywords on the title
    # posts = (db.query(models.Post).filter(models.Post.title.contains(search))
    #          .limit(limit).offset(skip).all())

    #This query return all posts including their votes and
    # possible to filter them by limit, skip and search with keywords on the title
    posts_incl_votes = ((db.query(models.Post, func.count(models.Vote.post_id). label("votes")).
               join(models.Vote, models.Vote.post_id == models.Post.id, isouter=True).
               group_by(models.Post.id)).
               filter(models.Post.title.contains(search)).limit(limit).offset(skip).
               all())
    return posts_incl_votes

# @router.get("/{id_post}", response_model=schemas.Post)
@router.get("/{id_post}", response_model=schemas.PostVotesOut)
def get_post(id_post: int, db: Session = Depends(get_db),
             current_user: int = Depends(oauth2.get_current_user)):
    # cursor.execute(""" SELECT * FROM posts WHERE id = %s """, (str(id_post), ))
    # post = cursor.fetchone()

    # Using the SQLAlchemy ORM
    #post = db.get(models.Post, id_post)

    # This query return one post including his votes
    post_include_vote = ((db.query(models.Post, func.count(models.Vote.post_id).label("votes")).
                         join(models.Vote, models.Vote.post_id == models.Post.id, isouter=True)).
                         group_by(models.Post.id).filter(models.Post.id == id_post)).first()
    if not post_include_vote:
        raise HTTPException(status_code=404, detail="Post not found")
    # Use the injected current_user
    # if post.owner_id != current_user.id:
    #     raise HTTPException(status_code=403, detail="You are not authorized to perform this action")
    return post_include_vote

@router.post("/", status_code=status.HTTP_201_CREATED, response_model=schemas.Post)
def create_posts(post: schemas.PostCreate, db: Session = Depends(get_db),
                 current_user: int = Depends(oauth2.get_current_user)):
    # cursor.execute("""INSERT INTO posts (title, content, published) VALUES (%s, %s, %s) RETURNING * """,
    #                (post.title, post.content, post.published))
    # new_post = cursor.fetchone()
    # conn.commit() # Save it the database postgres

    # Using the SQLAlchemy ORM
    new_post = models.Post(owner_id = current_user.id, **post.model_dump())
    db.add(new_post)
    db.commit()
    db.refresh(new_post)
    return new_post

@router.delete("/{id_post}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id_post: int, db: Session = Depends(get_db),
                current_user: int = Depends(oauth2.get_current_user)):
    # cursor.execute(""" DELETE FROM posts WHERE id = %s RETURNING * """, (str(id_post), ))
    # deleted_post = cursor.fetchone()
    # conn.commit() # Commit to the database

    # Using the SQLAlchemy ORM
    post = db.get(models.Post, id_post)
    if post is None:
        raise HTTPException(status_code=404, detail="Post not found")
    # Use the injected current_user
    if post.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="You are not authorized to perform this action")
    db.delete(post)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.put("/{id_post}", status_code=status.HTTP_202_ACCEPTED, response_model=schemas.Post)
def update_post(id_post: int, post: schemas.PostUpdate, db: Session = Depends(get_db),
                current_user: int = Depends(oauth2.get_current_user)):
    # cursor.execute(""" UPDATE posts SET title = %s, content = %s, published = %s WHERE id = %s RETURNING * """,
    #                (post.title, post.content, post.published, str(id_post)))
    # updated_post = cursor.fetchone()
    # conn.commit() #Commit to the database

    # Using the SQLAlchemy
    post_query = db.query(models.Post).filter(models.Post.id == id_post)
    existing_post = post_query.first()
    if existing_post is None:
        raise HTTPException(status_code=404, detail= f"Post with id: {id_post} does not exist")
    # Use the injected current_user
    if existing_post.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="You are not authorized to perform this action")
    post_query.update(post.model_dump(), synchronize_session=False)
    db.commit()
    updated_post = post_query.first()  # Fetch the updated row
    return updated_post


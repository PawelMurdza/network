from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import IntegrityError
from django import forms
from django.http import HttpResponse, HttpResponseRedirect, JsonResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt
import json
from .models import User, Post, Follow


def index(request):
    all_posts = Post.objects.all().order_by('-timestamp')

    # Implement pagination
    paginator = Paginator(all_posts, 10)  # Show 10 posts per page
    page_number = request.GET.get('page')  # Get the page number from the query parameters
    page_obj = paginator.get_page(page_number)  # Retrieve the specified page

    form = NewPostForm()
    return render(request, "network/index.html", {"page_obj": page_obj, "form": form})


def login_view(request):
    if request.method == "POST":

        # Attempt to sign user in
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        # Check if authentication successful
        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        else:
            return render(request, "network/login.html", {
                "message": "Invalid username and/or password."
            })
    else:
        return render(request, "network/login.html")


def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("index"))


def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]

        # Ensure password matches confirmation
        password = request.POST["password"]
        confirmation = request.POST["confirmation"]
        if password != confirmation:
            return render(request, "network/register.html", {
                "message": "Passwords must match."
            })

        # Attempt to create new user
        try:
            user = User.objects.create_user(username, email, password)
            user.save()
        except IntegrityError:
            return render(request, "network/register.html", {
                "message": "Username already taken."
            })
        login(request, user)
        return HttpResponseRedirect(reverse("index"))
    else:
        return render(request, "network/register.html")


class NewPostForm(forms.Form):
    content = forms.CharField(
        widget=forms.Textarea(attrs={
            'placeholder': 'Write something...',
            'class': 'form-control',
            'id': 'new-post-content',
            'rows': 4
        }),
        label="",
        required=True
    )


@login_required
@csrf_exempt
def new_post(request):
    if request.method == "POST":
        form = NewPostForm(request.POST)
        if form.is_valid():
            content = form.cleaned_data['content']
            post = Post(user=request.user, content=content)
            post.save()
            return redirect("index")  # Redirect back to the index page after saving
        else:
            return render(request, "network/index.html", {"form": form})  # Re-render with error messages if invalid
    else:
        form = NewPostForm()
        return render(request, "network/index.html", {"form": form})


@login_required
@csrf_exempt
def toggle_like(request, post_id):
    post = get_object_or_404(Post, id=post_id)

    if request.method == "POST":
        if request.user in post.liked_by.all():
            post.liked_by.remove(request.user)
            liked = False
        else:
            post.liked_by.add(request.user)
            liked = True

        # Return the updated like count and like status
        return JsonResponse({"liked": liked, "likes_count": post.liked_by.count()})
    return JsonResponse({"error": "POST request required."}, status=400)


@csrf_exempt
def profile(request, username):
    profile_user = get_object_or_404(User, username=username)
    posts = Post.objects.filter(user=profile_user).order_by('-timestamp')

    # Check if the logged-in user is following
    is_following = request.user.is_authenticated and Follow.objects.filter(follower=request.user, following=profile_user).exists()

    # Follow stats
    followers_count = Follow.objects.filter(following=profile_user).count()
    following_count = Follow.objects.filter(follower=profile_user).count()

    # Pagination
    paginator = Paginator(posts, 10)
    page_obj = paginator.get_page(request.GET.get('page'))

    context = {
        "profile_user": profile_user,
        "page_obj": page_obj,
        "followers_count": followers_count,
        "following_count": following_count,
        "is_following": is_following,
    }
    return render(request, "network/profile.html", context)


@login_required
@csrf_exempt
def toggle_follow(request, username):
    profile_user = get_object_or_404(User, username=username)

    # Prevent following/unfollowing oneself
    if profile_user != request.user:

        # Retrieve or create follow relationship; created is True if new.
        follow_instance, created = Follow.objects.get_or_create(follower=request.user, following=profile_user)

        # If the follow relationship exists, delete it (unfollow), otherwise, keep it (follow)
        if not created:
            follow_instance.delete()
    return redirect("profile", username=username)


@login_required
@csrf_exempt
def following(request):
    followed_users = request.user.following.values_list('following', flat=True)

    # Check if the user follows anyone
    if not followed_users:
        return render(request, "network/following.html", {"no_following": True})

    # Filter posts to only include those made by followed users, in reverse chronological order
    followed_posts = Post.objects.filter(user__in=followed_users).order_by('-timestamp')

    # Set up pagination for followed posts
    paginator = Paginator(followed_posts, 10)  # Show 10 posts per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, "network/following.html", {
        "page_obj": page_obj,
        "no_following": False
    })


@login_required
@csrf_exempt
def edit_post(request, post_id):
    post = get_object_or_404(Post, id=post_id, user=request.user)

    if request.method == "POST":
        data = json.loads(request.body)
        new_content = data.get("content", "").strip()

        if new_content:
            post.content = new_content
            post.save()
            return JsonResponse({"success": True})
        else:
            return JsonResponse({"error": "Content cannot be empty."}, status=400)

    # Only allow POST requests to avoid unauthorized access or editing attempts
    return JsonResponse({"error": "POST request required."}, status=400)





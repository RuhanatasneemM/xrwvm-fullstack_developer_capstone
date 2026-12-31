
from .restapis import get_request, analyze_review_sentiments, post_review
from .models import CarMake, CarModel
from .populate import initiate

from django.contrib.auth.models import User
from django.contrib.auth import login, authenticate, logout
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

import logging
import json


# Get an instance of a logger
logger = logging.getLogger(__name__)


# Login user
@csrf_exempt
def login_user(request):
    data = json.loads(request.body)
    username = data['userName']
    password = data['password']

    user = authenticate(username=username, password=password)

    data = {"userName": username}

    if user is not None:
        login(request, user)
        data = {
            "userName": username,
            "status": "Authenticated"
        }

    return JsonResponse(data)


# Logout user
def logout_request(request):
    logout(request)
    data = {"userName": ""}
    return JsonResponse(data)


# Get dealerships
def get_dealerships(request, state="All"):
    if state == "All":
        endpoint = "/fetchDealers"
    else:
        endpoint = "/fetchDealers/" + state

    dealerships = get_request(endpoint)

    return JsonResponse({
        "status": 200,
        "dealers": dealerships
    })


# Get dealer reviews and analyze sentiment
def get_dealer_reviews(request, dealer_id):
    if dealer_id:
        endpoint = "/fetchReviews/dealer/" + str(dealer_id)
        reviews = get_request(endpoint)

        if reviews is None:
            return JsonResponse({
                "status": 500,
                "message": "Unable to fetch reviews"
            }, status=500)

        for review_detail in reviews:
            response = analyze_review_sentiments(
                review_detail['review']
            )

            print("Sentiment response:", response)

            if isinstance(response, dict) and 'sentiment' in response:
                review_detail['sentiment'] = response['sentiment']
            else:
                review_detail['sentiment'] = 'neutral'

        return JsonResponse({
            "status": 200,
            "reviews": reviews
        })

    else:
        return JsonResponse({
            "status": 400,
            "message": "Bad Request"
        })


# Get dealer details
def get_dealer_details(request, dealer_id):
    if dealer_id:
        endpoint = "/fetchDealer/" + str(dealer_id)
        dealership = get_request(endpoint)

        return JsonResponse({
            "status": 200,
            "dealer": dealership
        })

    else:
        return JsonResponse({
            "status": 400,
            "message": "Bad Request"
        })


# Add review
def add_review(request):
    if request.user.is_anonymous == False:
        data = json.loads(request.body)

        try:
            response = post_review(data)

            return JsonResponse({
                "status": 200
            })

        except Exception as e:
            print("Error posting review:", e)

            return JsonResponse({
                "status": 401,
                "message": "Error in posting review"
            })

    else:
        return JsonResponse({
            "status": 403,
            "message": "Unauthorized"
        })


# Register user
@csrf_exempt
def registration(request):
    data = json.loads(request.body)

    username = data['userName']
    password = data['password']
    first_name = data['firstName']
    last_name = data['lastName']
    email = data['email']

    if User.objects.filter(username=username).exists():
        return JsonResponse({
            "userName": username,
            "error": "Already Registered"
        })

    user = User.objects.create_user(
        username=username,
        first_name=first_name,
        last_name=last_name,
        password=password,
        email=email
    )

    login(request, user)

    return JsonResponse({
        "userName": username,
        "status": "Authenticated"
    })


# Get car models
def get_cars(request):
    count = CarMake.objects.filter().count()
    print(count)

    if count == 0:
        initiate()

    car_models = CarModel.objects.select_related('car_make')
    cars = []

    for car_model in car_models:
        cars.append({
            "CarModel": car_model.name,
            "CarMake": car_model.car_make.name
        })

    return JsonResponse({
        "CarModels": cars
    })

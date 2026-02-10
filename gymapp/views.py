
from typing import Any
from django.shortcuts import render,redirect, get_object_or_404
from django.template import loader
from django.contrib import messages
from .models import Customer,Feature, MembershipType, Card, Cart, AdditionalFeature, CartFeature, ReviewRating, Order, Payment, Orderdetail
from django.http import HttpResponse,JsonResponse
from django.views.generic import DeleteView,ListView,CreateView,UpdateView,DetailView
from django.db.models import Q
from datetime import date
from django.contrib.auth.hashers import make_password, check_password
from django import forms
from django.utils import timezone
import razorpay
from django.conf import settings
from django.contrib.auth.decorators import login_required



# Create your views here.

# def home(request):
#     features = Feature.objects.all()
#     temp = loader.get_template("index.html")
#     return render(request, 'index.html', {'features': features})
class homepage(ListView):
    model = Feature
    template_name = 'homepage.html'
    features = Feature.objects.all()
    context_object_name = "features"

        
    def homepage(request):
        if request.method == "GET" :
            return render(request, 'homepage.html')


class home(ListView):
    model = Feature
    template_name = 'index.html'
    features = Feature.objects.all()
    context_object_name = "features"


    def get_context_data(self, **kwargs):
        data = self.request.session['sessionvalue']
        reviews = ReviewRating.objects.all()
        context = super().get_context_data(**kwargs)

        for review in reviews:
            review.stars = range(review.rating)
            review.empty_stars = range(5 - review.rating)

        context['session'] = data
        context['reviews'] = reviews
        return context 
        
    def home(request):
        if request.method == "GET" :
            return render(request, 'index.html')
        
def video_view(request):
    return render(request, 'index.html')



# def join(request):
#     temp = loader.get_template("join.html")
#     return render(request, 'join.html')

def pricing(request):
    session_value = request.session.get('sessionvalue')

    context = {
        'session': session_value,
    }
    return render(request, 'pricing.html', context)




def join(request):
    if request.method == "GET":
        return render(request, 'join.html')
    elif request.method == "POST":
        name = request.POST.get('name')
        gender = request.POST.get('gender')
        email = request.POST.get('email')
        address = request.POST.get('address')
        phoneno = request.POST.get('phoneno')
        password = request.POST.get('password')
        epassword = make_password(password)

        cutobj = Customer(name=name, gender =gender, password=epassword, email=email, address=address, phoneno=phoneno)
        cutobj.save()
        return redirect('../login/')
    

def login(request):
    if request.method == "GET":
         return render(request, 'login.html')
    elif request.method =="POST":
        user = request.POST.get('username')
        password = request.POST.get('password')

        cust = Customer.objects.filter(email=user)
        if cust:
            custobj = Customer.objects.get(email=user)

            flag = check_password(password,custobj.password)

            if flag:
                request.session['sessionvalue'] =  custobj.email
                return redirect('../home/')
            else:
                return render(request, 'login.html',{'msg': 'Incorrect Username or Password !'})
        else:
            return render(request, 'login.html', {'msg': 'Incorrect Username or Password !'})



def profile_view(request):
    custsession = request.session.get('sessionvalue')
    customer = get_object_or_404(Customer, email=custsession)


    context = {
        'customer': customer,
        'session' : custsession,
    }
    return render(request, 'profile.html', context)

def get_cards(request, type):
    membership_type = MembershipType.objects.get(name__iexact=type)
    cards = Card.objects.filter(membership_type=membership_type)
    cards_list = list(cards.values('title', 'image', 'description'))
    return JsonResponse(cards_list, safe=False)


 
def membership_view(request):
    custsession = request.session.get('sessionvalue')

    if not custsession:
        messages.error(request, 'You must be logged in to add items to the cart.')
        return redirect('login')  
    membership_types = MembershipType.objects.all()
    selected_type = request.GET.get('type')
    additional_features = AdditionalFeature.objects.all()
    cards = Card.objects.filter(membership_type__name__iexact=selected_type) if selected_type else []
    return render(request, 'packages.html', {
        'membership_types': membership_types,
        'cards': cards,
        'selected_type': selected_type,
        'additional_features': additional_features,
        'session' : custsession,
    })

# def additional_features_list(request):
#     additional_features = AdditionalFeature.objects.all()
#     print(additional_features)
#     return render(request, 'packages.html', {'additional_features': additional_features})


# def add_to_cart(request, card_id):
#     card = get_object_or_404(Card, id=card_id)
#     custsession = request.session['sessionvalue']
#     customer = Customer.objects.get(email=custsession)  
    
#     # Check if there are already items in the cart
#     existing_cart_items = Cart.objects.filter(customer=customer)
    
#     if existing_cart_items.exists():
#         # If a different card is already in the cart, show an error
#         if existing_cart_items.first().card != card:
#             messages.error(request, 'You can only have one type of card in your cart.')
#             return redirect('cart_view')

#     # Proceed to add or update the cart item
#     cart, created = Cart.objects.get_or_create(customer=customer, card=card)
#     if not created:
#         cart.quantity += 1
#         cart.save()

#     return redirect('cart_view')

# def add_feature_to_cart(request, feature_id):
#     feature = get_object_or_404(AdditionalFeature, id=feature_id)
#     custsession = request.session.get('sessionvalue')
#     if not custsession:
#         messages.error(request, 'You must be logged in to add items to the cart.')
#         return redirect('login')  # Replace 'login' with your login view name
    
#     customer = get_object_or_404(Customer, email=custsession)

#     # Get or create the customer's cart
#     cart, created = Cart.objects.get_or_create(customer=customer)
    
#     # Add the feature to the cart
#     CartFeature.objects.create(cart=cart, feature=feature)

#     return redirect('cart_view')


def add_to_cart(request, item_type, item_id):
    custsession = request.session.get('sessionvalue')
    if not custsession:
        messages.error(request, 'You must be logged in to add items to the cart.')
        return redirect('login')  
    
    customer = get_object_or_404(Customer, email=custsession)
    cart, created = Cart.objects.get_or_create(customer=customer)
    
    if item_type == 'card':
        card = get_object_or_404(Card, id=item_id)
        
        # Check if a different card is already in the cart
        existing_cart_items = Cart.objects.filter(customer=customer, card__isnull=False)
        if existing_cart_items.exists() and existing_cart_items.first().card != card:
            messages.error(request, 'You can only have one type of card in your cart.')
            return redirect('cart_view')

        # Add or update the card in the cart
        cart_item, created = Cart.objects.get_or_create(customer=customer, card=card)
        if not created:
            cart_item.quantity += 1
            cart_item.save()

    elif item_type == 'feature':
        feature = get_object_or_404(AdditionalFeature, id=item_id)
        
        # Check if the feature is already in the cart
        existing_feature = CartFeature.objects.filter(cart=cart, feature=feature).first()
        if existing_feature:
            messages.error(request, 'This feature is already in your cart.')
        else:
            # Add the feature to the cart
            CartFeature.objects.create(cart=cart, feature=feature)

    return redirect('cart_view')


def add_online_training(request):
    # Assuming the ID of the "Online Training" feature is known
    online_training_id = 4  # Replace with the actual ID of the "Online Training" feature
    return add_to_cart(request, 'feature', online_training_id)


def cart_view(request):
    custsession = request.session.get('sessionvalue')
    if not custsession:
        messages.error(request, 'You must be logged in to view the cart.')
        return redirect('login')  # Replace 'login' with your login view name

    customer = get_object_or_404(Customer, email=custsession)
    
    # Fetch both card items and feature items for the customer's cart
    cart_items = Cart.objects.filter(customer=customer, card__isnull=False)
    cart_features = CartFeature.objects.filter(cart__customer=customer)

    total_amount = 0
    
    for item in cart_items:
        # Check if the card object exists before accessing its attributes
        if item.card:
            total_amount += item.card.total_price * item.quantity
        
    for feature in cart_features:
        total_amount += feature.feature.price

    context = {
        'cart_items': cart_items,
        'cart_features': cart_features,
        'total_amount': total_amount,
        'session' : custsession
    }
    return render(request, 'cart.html', context)


def remove_feature_from_cart(request, feature_id):
    custsession = request.session.get('sessionvalue')
    if not custsession:
        messages.error(request, 'You must be logged in to remove items from the cart.')
        return redirect('login')

    customer = get_object_or_404(Customer, email=custsession)
    
    # Retrieve the cart associated with the customer
    cart = get_object_or_404(Cart, customer=customer)
    
    # Retrieve the feature to be removed
    feature = get_object_or_404(AdditionalFeature, id=feature_id)

    # Find the CartFeature entry
    cart_feature = get_object_or_404(CartFeature, cart=cart, feature=feature)

    # Delete the CartFeature entry
    cart_feature.delete()

    # Debugging statement to check if the entry is deleted
    if not CartFeature.objects.filter(cart=cart, feature=feature).exists():
        messages.success(request, 'Feature removed from cart successfully.')
    else:
        messages.error(request, 'Failed to remove feature from cart.')

    return redirect('cart_view')


def update_quantity(request, cart_id, action):
    cart_item = get_object_or_404(Cart, id=cart_id)
    if action == 'increase':
        cart_item.quantity += 1
        cart_item.save()
    elif action == 'decrease':
        if cart_item.quantity > 1:
            cart_item.quantity -= 1
            cart_item.save()
        else:
            cart_item.delete()
    return redirect('cart_view')


def fitnessathome(request):
    custsession = request.session.get('sessionvalue')
    return render(request, 'fitnessathome.html', {'session' : custsession})

def add_review(request):
    session_email = request.session.get('sessionvalue')
    if not session_email:
        messages.error(request, 'You must be logged in to add a review.')
        return redirect('login')  # Replace 'login' with your login view name

    customer = get_object_or_404(Customer, email=session_email)  # Fetch Customer based on session email

    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        rating = int(request.POST.get('rating'))

        if rating < 1 or rating > 5:
            messages.error(request, 'Rating must be between 1 and 5.')
            return redirect('add_review')

        review = ReviewRating.objects.create(
            title=title,
            description=description,
            rating=rating,
            customer=customer,  
            created_at=timezone.now()
        )

        messages.success(request, 'Review submitted successfully.')
        return redirect('home')

    return render(request, 'review_form.html', {'session': session_email})


def reviews_list(request):
    reviews = ReviewRating.objects.all()

    for review in reviews:
        review.stars = range(review.rating)
        review.empty_stars = range(5 - review.rating)

    context = {
        'reviews': reviews,
    }
    return redirect ('home', context)
    # return render(request, 'index.html', context)

def summary_view(request):
    custsession = request.session.get('sessionvalue')
    if not custsession:
        messages.error(request, 'You must be logged in to view the summary.')
        return redirect('login')  # Replace 'login' with your login view name

    customer = get_object_or_404(Customer, email=custsession)

    # Fetch both card items and feature items for the customer's cart
    cart_items = Cart.objects.filter(customer=customer, card__isnull=False)
    cart_features = CartFeature.objects.filter(cart__customer=customer)

    total_amount = 0

    for item in cart_items:
        # Check if the card object exists before accessing its attributes
        if item.card:
            total_amount += item.card.total_price * item.quantity

    for feature in cart_features:
        total_amount += feature.feature.price

    context = {
        'cart_items': cart_items,
        'cart_features': cart_features,
        'total_amount': total_amount,
        'session' : custsession,
    }
    return render(request, 'summary.html', context)

def placeorder(request):
    fn = request.POST.get('fn')
    ln = request.POST.get('ln')
    phoneno = request.POST.get('phoneno')
    address = request.POST.get('address')
    city = request.POST.get('city')
    state = request.POST.get('state')
    pincode = request.POST.get('pincode')

    datev = date.today()
    orderobj = Order(firstname=fn, lastname=ln, phoneno=phoneno, address=address, city=city, state=state, pincode=pincode, orderdate=datev, orderstatus='pending')
    orderobj.save()
    
    ono = str(orderobj.id) + str(datev).replace('-', '')
    orderobj.ordernumber = ono
    orderobj.save()

    custsession = request.session.get('sessionvalue')
    customer = get_object_or_404(Customer, email=custsession)
    cart_items = Cart.objects.filter(customer=customer, card__isnull=False)
    cart_features = CartFeature.objects.filter(cart__customer=customer)
    
    total_amount = 0

    for item in cart_items:
        # Check if the card object exists before accessing its attributes
        if item.card:
            total_amount += item.card.total_price * item.quantity

    for feature in cart_features:
        total_amount += feature.feature.price

    context = {
        'session' : custsession,
        'cart_items': cart_items,
        'cart_features': cart_features,
        'total_amount': total_amount,
        'orderobj': orderobj,
    }
    
    from django.core.mail import EmailMessage

    sm = EmailMessage('Order Placed', f'Get ready to join gym today itself. Total bill of your order is ₹{total_amount}', to=['rambovalo2404@gmail.com'])
    sm.send()

    # authorize razorpay client with API Keys.
    razorpay_client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
 
    currency = 'INR'
    amount = 20000  # Rs. 200
 
    # Create a Razorpay Order
    razorpay_order = razorpay_client.order.create(dict(amount=amount, currency=currency, payment_capture='0'))
 
    # order id of newly created order.
    razorpay_order_id = razorpay_order['id']
    callback_url = '../home'
 
    # pass these details to frontend.
    context['razorpay_order_id'] = razorpay_order_id
    context['razorpay_merchant_key'] = settings.RAZORPAY_KEY_ID
    context['razorpay_amount'] = amount
    context['currency'] = currency
    context['callback_url'] = callback_url

    return render(request, 'payment.html', context)

 
# def success(request):
#     orderid = request.GET.get('order_id')
#     tid = request.GET.get('payment_id')
#     request.session['sessionvalue'] = request.GET.get('session')
#     custsession = request.session['sessionvalue']
#     customerobj = Customer.objects.get(email=custsession)
#     cart_items = Cart.objects.filter(customerid=customerobj)
#     cart_view = Cart.objects.filter(customer=customerobj)
#     cart_features = CartFeature.objects.filter(cart__customer=customerobj)
#     orderobj = Order.objects.get(orderumber = orderid)

#     paymentobj = Payment(cid = customerobj, oid = orderobj, paymentstatus = 'Paid', transactionid = tid, paymentmode = 'Razor Pay')
#     paymentobj.save()

#     for i in cart_items:
#         orderdetailobj = Orderdetail(ordernumber = orderid, cid = customerobj, cart_view = cart_view , quantity = i.quantity, total_amount = total_amount, paymentid = paymentobj)

#         i.delete()

#     total_amount = 0

#     for item in cart_items:
#         # Check if the card object exists before accessing its attributes
#         if item.card:
#             total_amount += item.card.total_price * item.quantity

#     for feature in cart_features:
#         total_amount += feature.feature.price

#     context = {
#         'session' : custsession,
#         'paymentobj' : paymentobj,
#         'cart_items': cart_items,
#         'cart_features': cart_features,
#         'total_amount': total_amount,
#         'cart_view' : cart_view,
#         'orderobj' : orderobj,
#         'orderdetailobj' : orderdetailobj,
#     }

#     return render(request, 'success.html', context)

def success(request):


    orderid = request.GET.get('order_id')
    tid = request.GET.get('payment_id')
    session_value = request.GET.get('session')
    request.session['sessionvalue'] = session_value

    
    request.session['sessionvalue'] = session_value

    if not session_value:
        messages.error(request, 'Session value is missing.')
        return redirect('login') 

    # Get the customer object
    try:
        customerobj = Customer.objects.get(email=session_value)
        print(f"Customer: {customerobj}")
    except Customer.DoesNotExist:
        messages.error(request, 'Customer does not exist.')
        return redirect('join') 

    cart_items = Cart.objects.filter(customer=customerobj, card__isnull=False)
    cart_features = CartFeature.objects.filter(cart__customer=customerobj)

    total_amount = 0
    for item in cart_items:
        if item.card:
            total_amount += item.card.total_price * item.quantity

    for feature in cart_features:
        total_amount += feature.feature.price


    # Get the order object
    try:
        orderobj = Order.objects.get(ordernumber=orderid)
        print(f"Order: {orderobj}")
    except Order.DoesNotExist:
        messages.error(request, 'Order does not exist.')
        return redirect('home')  

    # Create payment object
    paymentobj = Payment(customerid=customerobj, oid=orderobj, paymentstatus='Paid', transactionid=tid, paymentmode='Razor Pay')
    paymentobj.save()
    print(f"Payment: {paymentobj}")

    # Create order details and delete cart items
    for i in cart_items:
        orderdetailobj = Orderdetail(
            ordernumber=orderobj.ordernumber,
            customerid=customerobj,
            productid=i.card,  
            featureid=None,  
            quantity=i.quantity,
            totalprice=i.card.total_price * i.quantity,
            paymentid=paymentobj
        )
        orderdetailobj.save()
        i.delete()
        print(f"Order Detail (Card): {orderdetailobj}")

    for feature in cart_features:
        orderdetailobj = Orderdetail(
            ordernumber=orderobj.ordernumber,
            customerid=customerobj,
            productid=None,  
            featureid=feature.feature,  
            quantity=1,  
            totalprice=feature.feature.price,
            paymentid=paymentobj
        )
        orderdetailobj.save()
        feature.delete()
        print(f"Order Detail (Feature): {orderdetailobj}")

    context = {
        'session': session_value,
        'paymentobj': paymentobj,
        'cart_items': cart_items,
        'cart_features': cart_features,
        'total_amount': total_amount,
        'orderobj': orderobj,
    }

    return render(request, 'success.html', context)


def order_history(request):
    custsession = request.session.get('sessionvalue')
    customer = get_object_or_404(Customer, email=custsession)
    orderid = request.GET.get('order_id')

    orders = Orderdetail.objects.filter(customerid=customer)
    order_details = Orderdetail.objects.filter(customerid=customer)
    payments = Payment.objects.filter(customerid=customer)

    order_totals = {}
    for order in order_details:
        total_amount = 0
        order_items = order_details.filter(ordernumber=order.ordernumber)
        for item in order_items:
            total_amount += item.totalprice
        order_totals[order.ordernumber] = total_amount

    context = {
        'customer': customer,
        'orders': orders,
        'order_details': order_details,
        'payments': payments,
        'order_totals': order_totals,
        'total_amount' : total_amount,
        'session' : custsession,
    }
    return render(request, 'order_history.html', context)

def logout(request):
    del(request.session['sessionvalue'])
    return redirect('../login/')
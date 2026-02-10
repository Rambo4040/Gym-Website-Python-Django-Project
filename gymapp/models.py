from django.db import models
from django.core.validators import MaxValueValidator, MinValueValidator
from django.contrib.auth.models import User


# Create your models here.

class Feature(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField()
    image = models.ImageField(upload_to='media')

class Customer(models.Model):
    name = models.CharField(max_length=20)
    gender = (("Male", "male"),("Female", "female"))
    gender = models.CharField(max_length=200, choices=gender)
    email = models.EmailField()
    address = models.TextField(max_length=200, default="MUMBAI")
    phoneno = models.BigIntegerField()
    password = models.CharField(max_length=200)

    class Meta:
        db_table = "customer"

    


class MembershipType(models.Model):
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name
    

class Card(models.Model):
    title = models.CharField(max_length=100)
    image = models.ImageField(upload_to='cards/')
    description = models.TextField()
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    price_per_month = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    membership_type = models.ForeignKey(MembershipType, on_delete=models.CASCADE)

    def __str__(self):
        return self.title
    
class AdditionalFeature(models.Model):
    image = models.ImageField(upload_to='additional_features/', null=True)
    title = models.CharField(max_length=100)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    

    def __str__(self):
        return self.title


class Cart(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    card = models.ForeignKey(Card, on_delete=models.CASCADE, null=True, blank=True)
    quantity = models.PositiveIntegerField(default=1)
    quantity = models.PositiveIntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)


    class Meta:
        db_table = "cart"

class CartFeature(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE)
    feature = models.ForeignKey(AdditionalFeature, on_delete=models.CASCADE)
    title = models.CharField(max_length=100, null=True)  # Add a field to store the title

    def save(self, *args, **kwargs):
        self.title = self.feature.title  # Automatically set the title from the feature
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.cart} - {self.feature}'
    
    class Meta:
        unique_together = ('cart', 'feature')


class ReviewRating(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    rating = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    customer = models.ForeignKey('Customer', on_delete=models.CASCADE, null=True) 
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
    

class Order(models.Model):
    ordernumber = models.CharField(max_length=100)
    orderdate = models.DateField(max_length=100)
    firstname = models.CharField(max_length=100)
    lastname = models.CharField(max_length=100)
    phoneno = models.BigIntegerField()
    address = models.CharField(max_length=200)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    pincode = models.IntegerField()
    orderstatus = models.CharField(max_length=100)

    class Meta:
        db_table = 'Order'

class Payment(models.Model):
    customerid = models.ForeignKey(Customer, on_delete= models.CASCADE)
    oid = models.ForeignKey(Order,on_delete= models.CASCADE)
    paymentstatus = models.CharField(max_length= 100, default= 'pending')
    transactionid = models.CharField(max_length=200)
    paymentmode = models.CharField(max_length= 100, default= 'paypal')

    class Meta:
        db_table = 'Payment'


class Orderdetail(models.Model):
    ordernumber = models.CharField(max_length=100)
    customerid = models.ForeignKey(Customer, on_delete=models.CASCADE)
    productid = models.ForeignKey(Card, on_delete=models.CASCADE, null=True, blank=True)
    featureid = models.ForeignKey(AdditionalFeature, on_delete=models.CASCADE, null=True, blank=True)
    quantity = models.IntegerField()
    totalprice = models.IntegerField()
    paymentid = models.ForeignKey(Payment, on_delete=models.CASCADE, null=True)
    created_at = models.DateField(auto_now=True)
    updated_at = models.DateField(auto_now=True)

    class Meta:
        db_table = 'Orderdetail'
from django.db import models
from django.contrib.auth.models import AbstractUser


# ---------------- LOGIN ----------------

class Login(AbstractUser):

    userType = models.CharField(
        max_length=50
    )

    viewPass = models.CharField(
        max_length=100,
        null=True,
        blank=True
    )

    def __str__(self):
        return self.username


# ---------------- USER PROFILE ----------------

class UserProfile(models.Model):

    loginid = models.ForeignKey(
        Login,
        on_delete=models.CASCADE
    )

    name = models.CharField(
        max_length=200
    )

    email = models.EmailField()

    phone = models.CharField(
        max_length=20
    )

    address = models.TextField()

    profile_pic = models.ImageField(
        upload_to="user_profiles",
        null=True,
        blank=True
    )

    latitude = models.FloatField(
        null=True,
        blank=True
    )

    longitude = models.FloatField(
        null=True,
        blank=True
    )

    def __str__(self):
        return self.name


# ---------------- PARKING SLOT OWNER ----------------

class SlotOwnerProfile(models.Model):

    loginid = models.ForeignKey(
        Login,
        on_delete=models.CASCADE
    )

    name = models.CharField(
        max_length=200
    )

    email = models.EmailField()

    phone = models.CharField(
        max_length=20
    )

    address = models.TextField()

    status = models.CharField(
        max_length=30,
        default="pending"
    )

    profile_pic = models.ImageField(
        upload_to="slot_owners",
        null=True,
        blank=True
    )

    latitude = models.FloatField(
        null=True,
        blank=True
    )

    longitude = models.FloatField(
        null=True,
        blank=True
    )

    def __str__(self):
        return self.name



# ---------------- PARKING AREA ----------------

class ParkingArea(models.Model):

    owner = models.ForeignKey(
        SlotOwnerProfile,
        on_delete=models.CASCADE
    )

    area_name = models.CharField(
        max_length=200
    )

    address = models.TextField()

    description = models.TextField(
        null=True,
        blank=True
    )

    latitude = models.FloatField(
        null=True,
        blank=True
    )

    longitude = models.FloatField(
        null=True,
        blank=True
    )

    status = models.CharField(
        max_length=30,
        default="active"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.area_name


# ---------------- PARKING SLOT ----------------

class ParkingSlot(models.Model):

    parking_area = models.ForeignKey(
        ParkingArea,
        on_delete=models.CASCADE
    )

    slot_number = models.CharField(
        max_length=50
    )

    slot_type = models.CharField(
        max_length=50,
        default="car"
    )

    status = models.CharField(
        max_length=50,
        default="available"
    )

    price_per_hour = models.FloatField(
        default=0
    )

    sensor_id = models.CharField(
        max_length=100,
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.parking_area.area_name} - {self.slot_number}"


    # ---------------- VEHICLE ----------------

class Vehicle(models.Model):

    user = models.ForeignKey(
        UserProfile,
        on_delete=models.CASCADE
    )

    vehicle_number = models.CharField(
        max_length=30,
        unique=True
    )

    vehicle_type = models.CharField(
        max_length=50
    )

    vehicle_model = models.CharField(
        max_length=100,
        null=True,
        blank=True
    )

    vehicle_color = models.CharField(
        max_length=50,
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.vehicle_number


# ---------------- PARKING BOOKING ----------------

class ParkingBooking(models.Model):

    user = models.ForeignKey(
        UserProfile,
        on_delete=models.CASCADE
    )

    vehicle = models.ForeignKey(
        Vehicle,
        on_delete=models.CASCADE
    )

    parking_slot = models.ForeignKey(
        ParkingSlot,
        on_delete=models.CASCADE
    )

    booking_date = models.DateField()

    start_time = models.TimeField()

    end_time = models.TimeField(
        null=True,
        blank=True
    )

    booking_status = models.CharField(
        max_length=50,
        default="booked"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.user.name} - {self.parking_slot.slot_number}"


# ---------------- PARKING RECORD ----------------

class ParkingRecord(models.Model):

    booking = models.ForeignKey(
        ParkingBooking,
        on_delete=models.CASCADE
    )

    entry_time = models.DateTimeField(
        null=True,
        blank=True
    )

    exit_time = models.DateTimeField(
        null=True,
        blank=True
    )

    duration_minutes = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    parking_fee = models.FloatField(
        default=0
    )

    status = models.CharField(
        max_length=50,
        default="active"
    )

    def __str__(self):
        return f"Parking Record #{self.id}"


# ---------------- PARKING SLOT REPORT ----------------

class SlotReport(models.Model):

    user = models.ForeignKey(
        UserProfile,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    parking_slot = models.ForeignKey(
        ParkingSlot,
        on_delete=models.CASCADE
    )

    issue_type = models.CharField(
        max_length=100
    )

    description = models.TextField()

    status = models.CharField(
        max_length=50,
        default="pending"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.parking_slot.slot_number} - {self.issue_type}"



# ---------------- FEEDBACK ----------------

class Feedback(models.Model):

    user = models.ForeignKey(
        UserProfile,
        on_delete=models.CASCADE
    )

    parking_area = models.ForeignKey(
        ParkingArea,
        on_delete=models.CASCADE
    )

    rating = models.IntegerField()

    message = models.TextField()

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.user.name} - {self.rating}"


# ---------------- COMPLAINT ----------------

class Complaint(models.Model):

    user = models.ForeignKey(
        UserProfile,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    parking_area = models.ForeignKey(
        ParkingArea,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    subject = models.CharField(
        max_length=200
    )

    message = models.TextField()

    reply = models.TextField(
        null=True,
        blank=True
    )

    status = models.CharField(
        max_length=30,
        default="pending"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.subject


# ---------------- NOTIFICATION ----------------

class Notification(models.Model):

    title = models.CharField(
        max_length=200
    )

    message = models.TextField()

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    target_role = models.CharField(
        max_length=50
    )

    def __str__(self):
        return self.title
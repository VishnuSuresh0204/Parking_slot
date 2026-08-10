
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Avg, Sum
from django.utils import timezone
from datetime import datetime

from .models import *
from .ml.predict import predict_occupancy


# ================================================================
# BASIC PAGES
# ================================================================

def index(request):
    return render(request, 'index.html')


# ================================================================
# 1. LOGIN & LOGOUT
# ================================================================

def login_view(request):

    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(
            username=username,
            password=password
        )

        if user is not None:

            auth_login(request, user)

            # ---------------- ADMIN ----------------

            if (
                user.is_superuser
                or user.is_staff
                or user.userType == "admin"
            ):

                request.session['lid'] = user.id
                request.session['admin_id'] = user.id

                messages.success(
                    request,
                    "Admin login successful"
                )

                return redirect("admin_dashboard")


            # ---------------- USER ----------------

            elif user.userType == "user":

                request.session['lid'] = user.id
                request.session['user_id'] = user.id

                messages.success(
                    request,
                    "Login successful"
                )

                return redirect("user_dashboard")


            # ---------------- SLOT OWNER ----------------

            elif user.userType == "slotowner":

                profile = SlotOwnerProfile.objects.filter(
                    loginid=user
                ).first()

                if profile and profile.status == "blocked":

                    messages.error(
                        request,
                        "Your account has been blocked by admin."
                    )

                    return redirect("login")


                if profile and profile.status == "pending":

                    messages.warning(
                        request,
                        "Your account is waiting for admin approval."
                    )

                    return redirect("login")


                request.session['lid'] = user.id
                request.session['owner_id'] = user.id

                messages.success(
                    request,
                    "Slot owner login successful"
                )

                return redirect("owner_dashboard")


            messages.error(
                request,
                "User type not allowed or not configured."
            )

            return render(
                request,
                "login.html"
            )


        else:

            messages.error(
                request,
                "Invalid username or password"
            )

            return render(
                request,
                "login.html"
            )


    return render(
        request,
        "login.html"
    )


# ================================================================
# LOGOUT
# ================================================================

def logout_view(request):

    auth_logout(request)

    request.session.flush()

    messages.success(
        request,
        "Logged out successfully"
    )

    return redirect("index")


# ================================================================
# 2. USER REGISTRATION
# ================================================================

def register_user(request):

    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")

        name = request.POST.get("name")
        email = request.POST.get("email")
        phone = request.POST.get("phone")
        address = request.POST.get("address")

        profile_pic = request.FILES.get("profile_pic")

        # Check username

        if Login.objects.filter(
            username=username
        ).exists():

            messages.error(
                request,
                "Username already exists."
            )

            return redirect("register_user")


        # Create Login

        user = Login.objects.create_user(
            username=username,
            password=password,
            userType="user",
            viewPass=password
        )


        # Create User Profile

        UserProfile.objects.create(
            loginid=user,
            name=name,
            email=email,
            phone=phone,
            address=address,
            profile_pic=profile_pic
        )


        messages.success(
            request,
            "Registration successful. You can now login."
        )

        return redirect("login")


    return render(
        request,
        "register_user.html"
    )


# ================================================================
# 3. SLOT OWNER REGISTRATION
# ================================================================

def register_slot_owner(request):

    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")

        name = request.POST.get("name")
        email = request.POST.get("email")
        phone = request.POST.get("phone")
        address = request.POST.get("address")

        profile_pic = request.FILES.get("profile_pic")


        # Check username

        if Login.objects.filter(
            username=username
        ).exists():

            messages.error(
                request,
                "Username already exists."
            )

            return redirect("register_slot_owner")


        # Create Login

        user = Login.objects.create_user(
            username=username,
            password=password,
            userType="slotowner",
            viewPass=password
        )


        # Create Slot Owner Profile

        SlotOwnerProfile.objects.create(
            loginid=user,
            name=name,
            email=email,
            phone=phone,
            address=address,
            profile_pic=profile_pic,
            status="pending"
        )


        messages.success(
            request,
            "Registration successful. Wait for admin approval."
        )

        return redirect("login")


    return render(
        request,
        "register_slot_owner.html"
    )


# ================================================================
# 4. ADMIN DASHBOARD
# ================================================================

@login_required
def admin_dashboard(request):

    if not (
        request.user.is_superuser
        or request.user.is_staff
        or request.user.userType == "admin"
    ):

        return redirect("login")


    total_users = UserProfile.objects.count()

    total_owners = SlotOwnerProfile.objects.count()

    total_areas = ParkingArea.objects.count()

    total_slots = ParkingSlot.objects.count()

    occupied_slots = ParkingSlot.objects.filter(
        status="occupied"
    ).count()

    available_slots = ParkingSlot.objects.filter(
        status="available"
    ).count()

    total_bookings = ParkingBooking.objects.count()

    total_records = ParkingRecord.objects.count()


    if total_slots > 0:

        occupancy_percentage = (
            occupied_slots / total_slots
        ) * 100

    else:

        occupancy_percentage = 0


    context = {

        "total_users": total_users,

        "total_owners": total_owners,

        "total_areas": total_areas,

        "total_slots": total_slots,

        "occupied_slots": occupied_slots,

        "available_slots": available_slots,

        "total_bookings": total_bookings,

        "total_records": total_records,

        "occupancy_percentage":
            round(occupancy_percentage, 2),

    }


    return render(
        request,
        "admin/dashboard.html",
        context
    )


# ================================================================
# 5. ADMIN - MANAGE USERS
# ================================================================

@login_required
def manage_users(request):

    if not (
        request.user.is_superuser
        or request.user.is_staff
        or request.user.userType == "admin"
    ):

        return redirect("login")


    users = UserProfile.objects.select_related(
        "loginid"
    ).all().order_by("-id")


    return render(
        request,
        "admin/manage_users.html",
        {
            "users": users
        }
    )


# ================================================================
# 6. ADMIN - MANAGE SLOT OWNERS
# ================================================================

@login_required
def manage_slot_owners(request):

    if not (
        request.user.is_superuser
        or request.user.is_staff
        or request.user.userType == "admin"
    ):

        return redirect("login")


    owners = SlotOwnerProfile.objects.select_related(
        "loginid"
    ).all().order_by("-id")


    return render(
        request,
        "admin/manage_slot_owners.html",
        {
            "owners": owners
        }
    )


# ================================================================
# 7. ADMIN - APPROVE SLOT OWNER
# ================================================================

@login_required
def approve_slot_owner(request, owner_id=None):

    if not (
        request.user.is_superuser
        or request.user.is_staff
        or request.user.userType == "admin"
    ):

        return redirect("login")


    owner_id = owner_id or request.GET.get("owner_id") or request.GET.get("id") or request.POST.get("owner_id") or request.POST.get("id")

    owner = get_object_or_404(
        SlotOwnerProfile,
        id=owner_id
    )


    owner.status = "approved"

    owner.save()


    owner.loginid.is_active = True

    owner.loginid.save()


    messages.success(
        request,
        f"{owner.name} has been approved."
    )


    return redirect(
        "manage_slot_owners"
    )


# ================================================================
# 8. ADMIN - BLOCK SLOT OWNER
# ================================================================

@login_required
def block_slot_owner(request, owner_id=None):

    if not (
        request.user.is_superuser
        or request.user.is_staff
        or request.user.userType == "admin"
    ):

        return redirect("login")


    owner_id = owner_id or request.GET.get("owner_id") or request.GET.get("id") or request.POST.get("owner_id") or request.POST.get("id")

    owner = get_object_or_404(
        SlotOwnerProfile,
        id=owner_id
    )


    owner.status = "blocked"

    owner.save()


    owner.loginid.is_active = False

    owner.loginid.save()


    messages.success(
        request,
        f"{owner.name} has been blocked."
    )


    return redirect(
        "manage_slot_owners"
    )


# ================================================================
# 9. ADMIN - TOGGLE USER
# ================================================================

@login_required
def toggle_user(request, user_id=None):

    if not (
        request.user.is_superuser
        or request.user.is_staff
        or request.user.userType == "admin"
    ):

        return redirect("login")


    user_id = user_id or request.GET.get("user_id") or request.GET.get("id") or request.POST.get("user_id") or request.POST.get("id")

    profile = get_object_or_404(
        UserProfile,
        id=user_id
    )


    login_obj = profile.loginid


    login_obj.is_active = not login_obj.is_active

    login_obj.save()


    if login_obj.is_active:

        messages.success(
            request,
            f"User {profile.name} activated."
        )

    else:

        messages.success(
            request,
            f"User {profile.name} blocked."
        )


    return redirect(
        "manage_users"
    )


# ================================================================
# 10. ADMIN - VIEW PARKING AREAS
# ================================================================

@login_required
def admin_parking_areas(request):

    if not (
        request.user.is_superuser
        or request.user.is_staff
        or request.user.userType == "admin"
    ):

        return redirect("login")


    areas = ParkingArea.objects.select_related(
        "owner"
    ).annotate(
        slot_count=Count("parkingslot")
    ).order_by("-id")


    return render(
        request,
        "admin/parking_areas.html",
        {
            "areas": areas
        }
    )


# ================================================================
# 11. ADMIN - VIEW BOOKINGS
# ================================================================

@login_required
def admin_bookings(request):

    if not (
        request.user.is_superuser
        or request.user.is_staff
        or request.user.userType == "admin"
    ):

        return redirect("login")


    bookings = ParkingBooking.objects.select_related(
        "user",
        "vehicle",
        "parking_slot",
        "parking_slot__parking_area"
    ).order_by("-created_at")


    return render(
        request,
        "admin/bookings.html",
        {
            "bookings": bookings
        }
    )


# ================================================================
# 12. ADMIN - VIEW COMPLAINTS
# ================================================================

@login_required
def admin_complaints(request):

    if not (
        request.user.is_superuser
        or request.user.is_staff
        or request.user.userType == "admin"
    ):

        return redirect("login")


    if request.method == "POST":

        complaint_id = request.POST.get(
            "complaint_id"
        )

        reply = request.POST.get(
            "reply"
        )

        complaint = get_object_or_404(
            Complaint,
            id=complaint_id
        )


        complaint.reply = reply

        complaint.status = "replied"

        complaint.save()


        messages.success(
            request,
            "Complaint replied successfully."
        )


        return redirect(
            "admin_complaints"
        )


    complaints = Complaint.objects.select_related(
        "user",
        "parking_area"
    ).order_by("-created_at")


    return render(
        request,
        "admin/complaints.html",
        {
            "complaints": complaints
        }
    )


# ================================================================
# 13. USER DASHBOARD
# ================================================================

@login_required
def user_dashboard(request):

    profile = get_object_or_404(
        UserProfile,
        loginid=request.user
    )


    vehicles = Vehicle.objects.filter(
        user=profile
    )


    bookings = ParkingBooking.objects.filter(
        user=profile
    ).select_related(
        "parking_slot",
        "parking_slot__parking_area"
    ).order_by("-created_at")[:10]


    total_bookings = ParkingBooking.objects.filter(
        user=profile
    ).count()


    active_bookings = ParkingBooking.objects.filter(
        user=profile,
        booking_status="booked"
    ).count()


    return render(
        request,
        "user/dashboard.html",
        {
            "profile": profile,
            "vehicles": vehicles,
            "bookings": bookings,
            "total_bookings": total_bookings,
            "active_bookings": active_bookings,
        }
    )


# ================================================================
# 14. USER PROFILE
# ================================================================

@login_required
def user_profile(request):

    profile = get_object_or_404(
        UserProfile,
        loginid=request.user
    )


    if request.method == "POST":

        profile.name = request.POST.get(
            "name",
            profile.name
        )

        profile.phone = request.POST.get(
            "phone",
            profile.phone
        )

        profile.email = request.POST.get(
            "email",
            profile.email
        )

        profile.address = request.POST.get(
            "address",
            profile.address
        )


        if "profile_pic" in request.FILES:

            profile.profile_pic = request.FILES[
                "profile_pic"
            ]


        profile.save()


        messages.success(
            request,
            "Profile updated successfully."
        )


        return redirect(
            "user_profile"
        )


    return render(
        request,
        "user/profile.html",
        {
            "profile": profile
        }
    )


# ================================================================
# 15. USER - ADD VEHICLE
# ================================================================

@login_required
def add_vehicle(request):

    profile = get_object_or_404(
        UserProfile,
        loginid=request.user
    )


    if request.method == "POST":

        vehicle_number = request.POST.get(
            "vehicle_number"
        )

        vehicle_type = request.POST.get(
            "vehicle_type"
        )

        vehicle_model = request.POST.get(
            "vehicle_model"
        )

        vehicle_color = request.POST.get(
            "vehicle_color"
        )


        if Vehicle.objects.filter(
            vehicle_number=vehicle_number
        ).exists():

            messages.error(
                request,
                "Vehicle number already exists."
            )

            return redirect(
                "add_vehicle"
            )


        Vehicle.objects.create(

            user=profile,

            vehicle_number=vehicle_number,

            vehicle_type=vehicle_type,

            vehicle_model=vehicle_model,

            vehicle_color=vehicle_color
        )


        messages.success(
            request,
            "Vehicle added successfully."
        )


        return redirect(
            "my_vehicles"
        )


    return render(
        request,
        "user/add_vehicle.html"
    )


# ================================================================
# 16. USER - MY VEHICLES
# ================================================================

@login_required
def my_vehicles(request):

    profile = get_object_or_404(
        UserProfile,
        loginid=request.user
    )


    vehicles = Vehicle.objects.filter(
        user=profile
    )


    return render(
        request,
        "user/my_vehicles.html",
        {
            "vehicles": vehicles
        }
    )


# ================================================================
# 17. USER - DELETE VEHICLE
# ================================================================

@login_required
def delete_vehicle(request, vehicle_id=None):

    profile = get_object_or_404(
        UserProfile,
        loginid=request.user
    )


    vehicle_id = vehicle_id or request.GET.get("vehicle_id") or request.GET.get("id") or request.POST.get("vehicle_id") or request.POST.get("id")

    vehicle = get_object_or_404(
        Vehicle,
        id=vehicle_id,
        user=profile
    )


    vehicle.delete()


    messages.success(
        request,
        "Vehicle deleted successfully."
    )


    return redirect(
        "my_vehicles"
    )


# ================================================================
# 18. USER - VIEW AVAILABLE PARKING
# ================================================================

@login_required
def available_slots(request):

    areas = ParkingArea.objects.filter(
        status="active"
    ).prefetch_related(
        "parkingslot_set"
    )


    slots = ParkingSlot.objects.filter(
        status="available"
    ).select_related(
        "parking_area"
    )


    return render(
        request,
        "user/available_slots.html",
        {
            "areas": areas,
            "slots": slots
        }
    )


# ================================================================
# 19. USER - BOOK PARKING SLOT
# ================================================================

@login_required
def book_slot(request, slot_id=None):

    profile = get_object_or_404(
        UserProfile,
        loginid=request.user
    )


    slot_id = slot_id or request.GET.get("slot_id") or request.GET.get("id") or request.POST.get("slot_id") or request.POST.get("id")

    slot = get_object_or_404(
        ParkingSlot,
        id=slot_id
    )


    vehicles = Vehicle.objects.filter(
        user=profile
    )


    if slot.status != "available":

        messages.error(
            request,
            "This parking slot is currently unavailable."
        )

        return redirect(
            "available_slots"
        )


    if request.method == "POST":

        vehicle_id = request.POST.get(
            "vehicle_id"
        )

        booking_date = request.POST.get(
            "booking_date"
        )

        start_time = request.POST.get(
            "start_time"
        )

        vehicle = get_object_or_404(
            Vehicle,
            id=vehicle_id,
            user=profile
        )


        ParkingBooking.objects.create(

            user=profile,

            vehicle=vehicle,

            parking_slot=slot,

            booking_date=booking_date,

            start_time=start_time,

            booking_status="booked"
        )


        slot.status = "reserved"

        slot.save()


        messages.success(
            request,
            "Parking slot booked successfully."
        )


        return redirect(
            "my_bookings"
        )


    return render(
        request,
        "user/book_slot.html",
        {
            "slot": slot,
            "vehicles": vehicles
        }
    )


# ================================================================
# 20. USER - MY BOOKINGS
# ================================================================

@login_required
def my_bookings(request):

    profile = get_object_or_404(
        UserProfile,
        loginid=request.user
    )


    bookings = ParkingBooking.objects.filter(
        user=profile
    ).select_related(
        "vehicle",
        "parking_slot",
        "parking_slot__parking_area"
    ).order_by("-created_at")


    return render(
        request,
        "user/my_bookings.html",
        {
            "bookings": bookings
        }
    )


# ================================================================
# 21. USER - CANCEL BOOKING
# ================================================================

@login_required
def cancel_booking(request, booking_id=None):

    profile = get_object_or_404(
        UserProfile,
        loginid=request.user
    )


    booking_id = booking_id or request.GET.get("booking_id") or request.GET.get("id") or request.POST.get("booking_id") or request.POST.get("id")

    booking = get_object_or_404(
        ParkingBooking,
        id=booking_id,
        user=profile
    )


    if booking.booking_status == "booked":

        booking.booking_status = "cancelled"

        booking.save()


        slot = booking.parking_slot

        slot.status = "available"

        slot.save()


        messages.success(
            request,
            "Booking cancelled successfully."
        )


    return redirect(
        "my_bookings"
    )


# ================================================================
# 22. USER - PARKING HISTORY
# ================================================================

@login_required
def parking_history(request):

    profile = get_object_or_404(
        UserProfile,
        loginid=request.user
    )


    records = ParkingRecord.objects.filter(
        booking__user=profile
    ).select_related(
        "booking",
        "booking__vehicle",
        "booking__parking_slot",
        "booking__parking_slot__parking_area"
    ).order_by("-entry_time")


    return render(
        request,
        "user/parking_history.html",
        {
            "records": records
        }
    )


# ================================================================
# 23. SLOT OWNER DASHBOARD
# ================================================================

@login_required
def owner_dashboard(request):

    owner = get_object_or_404(
        SlotOwnerProfile,
        loginid=request.user
    )


    areas = ParkingArea.objects.filter(
        owner=owner
    )


    slots = ParkingSlot.objects.filter(
        parking_area__owner=owner
    )


    total_slots = slots.count()

    available_slots_count = slots.filter(
        status="available"
    ).count()

    occupied_slots_count = slots.filter(
        status="occupied"
    ).count()

    reserved_slots_count = slots.filter(
        status="reserved"
    ).count()


    bookings = ParkingBooking.objects.filter(
        parking_slot__parking_area__owner=owner
    ).select_related(
        "user",
        "vehicle",
        "parking_slot"
    ).order_by("-created_at")[:10]


    return render(
        request,
        "owner/dashboard.html",
        {

            "owner": owner,

            "areas": areas,

            "total_slots": total_slots,

            "available_slots":
                available_slots_count,

            "occupied_slots":
                occupied_slots_count,

            "reserved_slots":
                reserved_slots_count,

            "bookings": bookings,
        }
    )


# ================================================================
# 24. SLOT OWNER PROFILE
# ================================================================

@login_required
def owner_profile(request):

    owner = get_object_or_404(
        SlotOwnerProfile,
        loginid=request.user
    )


    if request.method == "POST":

        owner.name = request.POST.get(
            "name",
            owner.name
        )

        owner.email = request.POST.get(
            "email",
            owner.email
        )

        owner.phone = request.POST.get(
            "phone",
            owner.phone
        )

        owner.address = request.POST.get(
            "address",
            owner.address
        )


        if "profile_pic" in request.FILES:

            owner.profile_pic = request.FILES[
                "profile_pic"
            ]


        owner.save()


        messages.success(
            request,
            "Profile updated successfully."
        )


        return redirect(
            "owner_profile"
        )


    return render(
        request,
        "owner/profile.html",
        {
            "owner": owner
        }
    )


# ================================================================
# 25. SLOT OWNER - ADD PARKING AREA
# ================================================================

@login_required
def add_parking_area(request):

    owner = get_object_or_404(
        SlotOwnerProfile,
        loginid=request.user
    )


    if request.method == "POST":

        area_name = request.POST.get(
            "area_name"
        )

        address = request.POST.get(
            "address"
        )

        description = request.POST.get(
            "description"
        )

        latitude = request.POST.get(
            "latitude"
        )

        longitude = request.POST.get(
            "longitude"
        )


        ParkingArea.objects.create(

            owner=owner,

            area_name=area_name,

            address=address,

            description=description,

            latitude=latitude or None,

            longitude=longitude or None
        )


        messages.success(
            request,
            "Parking area added successfully."
        )


        return redirect(
            "manage_parking_areas"
        )


    return render(
        request,
        "owner/add_parking_area.html"
    )


# ================================================================
# 26. SLOT OWNER - MANAGE PARKING AREAS
# ================================================================

@login_required
def manage_parking_areas(request):

    owner = get_object_or_404(
        SlotOwnerProfile,
        loginid=request.user
    )


    areas = ParkingArea.objects.filter(
        owner=owner
    ).annotate(
        slot_count=Count("parkingslot")
    )


    return render(
        request,
        "owner/manage_parking_areas.html",
        {
            "areas": areas
        }
    )


# ================================================================
# 27. SLOT OWNER - ADD PARKING SLOT
# ================================================================

@login_required
def add_parking_slot(request, area_id=None):

    owner = get_object_or_404(
        SlotOwnerProfile,
        loginid=request.user
    )


    area_id = area_id or request.GET.get("area_id") or request.GET.get("id") or request.POST.get("area_id") or request.POST.get("id")

    area = get_object_or_404(
        ParkingArea,
        id=area_id,
        owner=owner
    )


    if request.method == "POST":

        slot_number = request.POST.get(
            "slot_number"
        )

        slot_type = request.POST.get(
            "slot_type"
        )

        price_per_hour = request.POST.get(
            "price_per_hour"
        )

        sensor_id = request.POST.get(
            "sensor_id"
        )


        ParkingSlot.objects.create(

            parking_area=area,

            slot_number=slot_number,

            slot_type=slot_type,

            price_per_hour=price_per_hour or 0,

            sensor_id=sensor_id
        )


        messages.success(
            request,
            "Parking slot added successfully."
        )


        return redirect(
            f"/manage_slots/?area_id={area.id}"
        )


    return render(
        request,
        "owner/add_parking_slot.html",
        {
            "area": area
        }
    )


# ================================================================
# 28. SLOT OWNER - MANAGE SLOTS
# ================================================================

@login_required
def manage_slots(request, area_id=None):

    owner = get_object_or_404(
        SlotOwnerProfile,
        loginid=request.user
    )


    area_id = area_id or request.GET.get("area_id") or request.GET.get("id") or request.POST.get("area_id") or request.POST.get("id")

    area = get_object_or_404(
        ParkingArea,
        id=area_id,
        owner=owner
    )


    slots = ParkingSlot.objects.filter(
        parking_area=area
    ).order_by("slot_number")


    return render(
        request,
        "owner/manage_slots.html",
        {
            "area": area,
            "slots": slots
        }
    )


# ================================================================
# 29. SLOT OWNER - UPDATE SLOT STATUS
# ================================================================

@login_required
def update_slot_status(request, slot_id=None):

    owner = get_object_or_404(
        SlotOwnerProfile,
        loginid=request.user
    )


    slot_id = slot_id or request.GET.get("slot_id") or request.GET.get("id") or request.POST.get("slot_id") or request.POST.get("id")

    slot = get_object_or_404(
        ParkingSlot,
        id=slot_id,
        parking_area__owner=owner
    )


    if request.method == "POST":

        new_status = request.POST.get(
            "status"
        )


        allowed_status = [
            "available",
            "occupied",
            "reserved",
            "maintenance"
        ]


        if new_status in allowed_status:

            slot.status = new_status

            slot.save()


            messages.success(
                request,
                "Parking slot status updated."
            )


    return redirect(
        f"/manage_slots/?area_id={slot.parking_area.id}"
    )


# ================================================================
# 30. SLOT OWNER - BOOKINGS
# ================================================================

@login_required
def owner_bookings(request):

    owner = get_object_or_404(
        SlotOwnerProfile,
        loginid=request.user
    )


    bookings = ParkingBooking.objects.filter(
        parking_slot__parking_area__owner=owner
    ).select_related(
        "user",
        "vehicle",
        "parking_slot",
        "parking_slot__parking_area"
    ).order_by("-created_at")


    return render(
        request,
        "owner/bookings.html",
        {
            "bookings": bookings
        }
    )


# ================================================================
# 31. SLOT OWNER - PARKING RECORDS
# ================================================================

@login_required
def owner_parking_records(request):

    owner = get_object_or_404(
        SlotOwnerProfile,
        loginid=request.user
    )


    records = ParkingRecord.objects.filter(
        booking__parking_slot__parking_area__owner=owner
    ).select_related(
        "booking",
        "booking__user",
        "booking__vehicle",
        "booking__parking_slot"
    ).order_by("-entry_time")


    return render(
        request,
        "owner/parking_records.html",
        {
            "records": records
        }
    )


# ================================================================
# 32. SLOT OWNER - PARKING ANALYTICS  (ML-powered)
# ================================================================

@login_required
def parking_analytics(request):

    # --------------------------------------------------------
    # Get logged-in slot owner
    # --------------------------------------------------------

    owner = SlotOwnerProfile.objects.get(
        loginid=request.user
    )


    # --------------------------------------------------------
    # Get parking areas owned by this owner
    # --------------------------------------------------------

    parking_areas = ParkingArea.objects.filter(
        owner=owner
    )


    # --------------------------------------------------------
    # Current date and time
    # --------------------------------------------------------

    now = datetime.now()

    current_hour = now.hour

    current_day = now.weekday()


    # --------------------------------------------------------
    # Overall statistics
    # --------------------------------------------------------

    total_slots = ParkingSlot.objects.filter(
        parking_area__owner=owner
    ).count()


    current_occupied = ParkingSlot.objects.filter(
        parking_area__owner=owner,
        status="occupied"
    ).count()


    current_available = ParkingSlot.objects.filter(
        parking_area__owner=owner,
        status="available"
    ).count()


    # --------------------------------------------------------
    # Other slot statuses
    # --------------------------------------------------------

    current_reserved = ParkingSlot.objects.filter(
        parking_area__owner=owner,
        status="reserved"
    ).count()


    current_maintenance = ParkingSlot.objects.filter(
        parking_area__owner=owner,
        status="maintenance"
    ).count()


    # --------------------------------------------------------
    # Occupancy percentage
    # --------------------------------------------------------

    if total_slots > 0:

        occupancy_percentage = round(
            (current_occupied / total_slots) * 100,
            2
        )

    else:

        occupancy_percentage = 0


    # --------------------------------------------------------
    # ML PREDICTION
    # --------------------------------------------------------

    if total_slots > 0:

        predicted_occupancy = predict_occupancy(

            hour=current_hour,

            day_of_week=current_day,

            total_slots=total_slots

        )

    else:

        predicted_occupancy = 0


    # --------------------------------------------------------
    # Predicted available slots
    # --------------------------------------------------------

    predicted_available = (

        total_slots -

        predicted_occupancy

    )


    # --------------------------------------------------------
    # Predicted occupancy percentage
    # --------------------------------------------------------

    if total_slots > 0:

        predicted_occupancy_percentage = round(

            (
                predicted_occupancy /
                total_slots
            ) * 100,

            2

        )

    else:

        predicted_occupancy_percentage = 0


    # --------------------------------------------------------
    # PARKING RECORD STATISTICS
    # --------------------------------------------------------

    total_records = ParkingRecord.objects.filter(

        booking__parking_slot__parking_area__owner=owner

    ).count()


    completed_records = ParkingRecord.objects.filter(

        booking__parking_slot__parking_area__owner=owner,

        status="completed"

    ).count()


    active_records = ParkingRecord.objects.filter(

        booking__parking_slot__parking_area__owner=owner,

        status="active"

    ).count()


    # --------------------------------------------------------
    # TOTAL PARKING REVENUE
    # --------------------------------------------------------

    parking_records = ParkingRecord.objects.filter(

        booking__parking_slot__parking_area__owner=owner

    )


    total_revenue = 0


    for record in parking_records:

        total_revenue += record.parking_fee


    total_revenue = round(
        total_revenue,
        2
    )


    # --------------------------------------------------------
    # CONTEXT
    # --------------------------------------------------------

    context = {

        "parking_areas":
            parking_areas,

        # Current statistics

        "total_slots":
            total_slots,

        "current_occupied":
            current_occupied,

        "current_available":
            current_available,

        "current_reserved":
            current_reserved,

        "current_maintenance":
            current_maintenance,

        "occupancy_percentage":
            occupancy_percentage,

        # ML prediction

        "predicted_occupancy":
            predicted_occupancy,

        "predicted_available":
            predicted_available,

        "predicted_occupancy_percentage":
            predicted_occupancy_percentage,

        # Parking records

        "total_records":
            total_records,

        "completed_records":
            completed_records,

        "active_records":
            active_records,

        # Revenue

        "total_revenue":
            total_revenue,

        # Current time

        "current_hour":
            current_hour,

        "current_day":
            current_day,

    }


    return render(

        request,

        "owner/analytics.html",

        context

    )


@login_required
def submit_feedback(request, area_id=None):

    profile = get_object_or_404(
        UserProfile,
        loginid=request.user
    )


    area_id = area_id or request.GET.get("area_id") or request.GET.get("id") or request.POST.get("area_id") or request.POST.get("id")

    area = get_object_or_404(
        ParkingArea,
        id=area_id
    )


    if request.method == "POST":

        rating = request.POST.get(
            "rating"
        )

        message = request.POST.get(
            "message"
        )


        Feedback.objects.create(

            user=profile,

            parking_area=area,

            rating=rating,

            message=message
        )


        messages.success(
            request,
            "Feedback submitted successfully."
        )


        return redirect(
            "user_dashboard"
        )


    return render(
        request,
        "user/feedback.html",
        {
            "area": area
        }
    )


# ================================================================
# 34. USER - COMPLAINT
# ================================================================

@login_required
def submit_complaint(request):

    profile = get_object_or_404(
        UserProfile,
        loginid=request.user
    )


    if request.method == "POST":

        parking_area_id = request.POST.get(
            "parking_area"
        )

        subject = request.POST.get(
            "subject"
        )

        message = request.POST.get(
            "message"
        )


        parking_area = None


        if parking_area_id:

            parking_area = ParkingArea.objects.filter(
                id=parking_area_id
            ).first()


        Complaint.objects.create(

            user=profile,

            parking_area=parking_area,

            subject=subject,

            message=message
        )


        messages.success(
            request,
            "Complaint submitted successfully."
        )


        return redirect(
            "user_dashboard"
        )


    areas = ParkingArea.objects.filter(
        status="active"
    )


    return render(
        request,
        "user/complaint.html",
        {
            "areas": areas
        }
    )


# ================================================================
# 35. PARKING ENTRY
# ================================================================

@login_required
def parking_entry(request, booking_id=None):

    profile = get_object_or_404(
        UserProfile,
        loginid=request.user
    )


    booking_id = booking_id or request.GET.get("booking_id") or request.GET.get("id") or request.POST.get("booking_id") or request.POST.get("id")

    booking = get_object_or_404(
        ParkingBooking,
        id=booking_id,
        user=profile
    )


    if request.method == "POST":

        if booking.booking_status != "booked":

            messages.error(
                request,
                "This booking cannot be started."
            )

            return redirect(
                "my_bookings"
            )


        ParkingRecord.objects.create(

            booking=booking,

            entry_time=timezone.now(),

            status="active"
        )


        booking.booking_status = "active"

        booking.save()


        slot = booking.parking_slot

        slot.status = "occupied"

        slot.save()


        messages.success(
            request,
            "Parking entry recorded successfully."
        )


    return redirect(
        "my_bookings"
    )


# ================================================================
# 36. PARKING EXIT
# ================================================================

@login_required
def parking_exit(request, record_id=None):

    profile = get_object_or_404(
        UserProfile,
        loginid=request.user
    )


    record_id = record_id or request.GET.get("record_id") or request.GET.get("id") or request.POST.get("record_id") or request.POST.get("id")

    record = get_object_or_404(
        ParkingRecord,
        id=record_id,
        booking__user=profile
    )


    if record.entry_time and not record.exit_time:

        exit_time = timezone.now()

        record.exit_time = exit_time


        duration = (
            exit_time - record.entry_time
        ).total_seconds() / 60


        record.duration_minutes = int(
            duration
        )


        hours = duration / 60

        price = record.booking.parking_slot.price_per_hour

        record.parking_fee = round(
            hours * price,
            2
        )


        record.status = "completed"

        record.save()


        booking = record.booking

        booking.booking_status = "completed"

        booking.save()


        slot = booking.parking_slot

        slot.status = "available"

        slot.save()


        messages.success(
            request,
            "Parking exit recorded successfully."
        )


    return redirect(
        "parking_history"
    )



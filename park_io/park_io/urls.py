from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.urls import path
from myapp import views


urlpatterns = [

    path('admin/', admin.site.urls),

    path('', views.index, name='index'),

    # ============================================================
    # LOGIN & REGISTRATION
    # ============================================================

    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    path('register_user/', views.register_user, name='register_user'),
    path('register_slot_owner/', views.register_slot_owner, name='register_slot_owner'),


    # ============================================================
    # ADMIN
    # ============================================================

    path('admin_dashboard/', views.admin_dashboard, name='admin_dashboard'),

    path('manage_users/', views.manage_users, name='manage_users'),
    path('toggle_user/', views.toggle_user, name='toggle_user'),

    path('manage_slot_owners/', views.manage_slot_owners, name='manage_slot_owners'),
    path('approve_slot_owner/', views.approve_slot_owner, name='approve_slot_owner'),
    path('block_slot_owner/', views.block_slot_owner, name='block_slot_owner'),

    path('admin_parking_areas/', views.admin_parking_areas, name='admin_parking_areas'),
    path('admin_bookings/', views.admin_bookings, name='admin_bookings'),
    path('admin_complaints/', views.admin_complaints, name='admin_complaints'),


    # ============================================================
    # USER
    # ============================================================

    path('user_dashboard/', views.user_dashboard, name='user_dashboard'),

    path('user_profile/', views.user_profile, name='user_profile'),

    path('add_vehicle/', views.add_vehicle, name='add_vehicle'),
    path('my_vehicles/', views.my_vehicles, name='my_vehicles'),
    path('delete_vehicle/', views.delete_vehicle, name='delete_vehicle'),

    path('available_slots/', views.available_slots, name='available_slots'),

    path('book_slot/', views.book_slot, name='book_slot'),

    path('my_bookings/', views.my_bookings, name='my_bookings'),
    path('cancel_booking/', views.cancel_booking, name='cancel_booking'),

    path('parking_history/', views.parking_history, name='parking_history'),

    path('parking_entry/', views.parking_entry, name='parking_entry'),
    path('parking_exit/', views.parking_exit, name='parking_exit'),

    path('submit_feedback/', views.submit_feedback, name='submit_feedback'),

    path('submit_complaint/', views.submit_complaint, name='submit_complaint'),


    # ============================================================
    # SLOT OWNER
    # ============================================================

    path('owner_dashboard/', views.owner_dashboard, name='owner_dashboard'),

    path('owner_profile/', views.owner_profile, name='owner_profile'),

    path('add_parking_area/', views.add_parking_area, name='add_parking_area'),
    path('manage_parking_areas/', views.manage_parking_areas, name='manage_parking_areas'),

    path('add_parking_slot/', views.add_parking_slot, name='add_parking_slot'),
    path('manage_slots/', views.manage_slots, name='manage_slots'),

    path('update_slot_status/', views.update_slot_status, name='update_slot_status'),

    path('owner_bookings/', views.owner_bookings, name='owner_bookings'),

    path('owner_parking_records/', views.owner_parking_records, name='owner_parking_records'),

    path('parking_analytics/', views.parking_analytics, name='parking_analytics'),

]


# ================================================================
# MEDIA FILES
# ================================================================

if settings.DEBUG:

    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )

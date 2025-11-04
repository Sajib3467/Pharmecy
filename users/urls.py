from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from .forms import CustomAuthenticationForm

app_name = 'users'

urlpatterns = [
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(
        template_name='users/login.html',
        authentication_form=CustomAuthenticationForm
    ), name='login'),
    path('logout/', views.custom_logout, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('change-password/', 
         auth_views.PasswordChangeView.as_view(template_name='users/change_password.html'),
         name='change_password'),
    path('change-password/done/', 
         auth_views.PasswordChangeDoneView.as_view(template_name='users/change_password_done.html'),
         name='password_change_done'),
    path('password-reset/', 
         auth_views.PasswordResetView.as_view(template_name='users/password_reset.html'),
         name='password_reset'),
    path('password-reset/done/', 
         auth_views.PasswordResetDoneView.as_view(template_name='users/password_reset_done.html'),
         name='password_reset_done'),
    path('reset/<uidb64>/<token>/',
         auth_views.PasswordResetConfirmView.as_view(template_name='users/password_reset_confirm.html'),
         name='password_reset_confirm'),
    path('reset/done/',
         auth_views.PasswordResetCompleteView.as_view(template_name='users/password_reset_complete.html'),
         name='password_reset_complete'),
    
    # Admin URLs
    path('admin-login/', views.admin_login, name='admin_login'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-products/', views.admin_products, name='admin_products'),
    path('admin-orders/', views.admin_orders, name='admin_orders'),
    path('admin-users/', views.admin_users, name='admin_users'),
    path('admin-categories/', views.admin_categories, name='admin_categories'),
    path('admin-reports/', views.admin_reports, name='admin_reports'),
    path('admin-order/<int:order_id>/', views.admin_order_detail, name='admin_order_detail'),
    path('admin-low-stock/', views.admin_low_stock, name='admin_low_stock'),
    path('admin-add-product/', views.admin_add_product, name='admin_add_product'),
    path('admin-edit-product/<int:product_id>/', views.admin_edit_product, name='admin_edit_product'),
    path('admin-delete-product/<int:product_id>/', views.admin_delete_product, name='admin_delete_product'),
    path('admin-add-category/', views.admin_add_category, name='admin_add_category'),
    path('admin-edit-category/<int:category_id>/', views.admin_edit_category, name='admin_edit_category'),
    path('admin-delete-category/<int:category_id>/', views.admin_delete_category, name='admin_delete_category'),
    path('admin-edit-user/<int:user_id>/', views.admin_edit_user, name='admin_edit_user'),
    path('admin-bulk-actions/', views.admin_bulk_actions, name='admin_bulk_actions'),
    path('admin-backup/', views.admin_backup, name='admin_backup'),
    
    # Email verification URLs
    path('verify-email/<int:user_id>/', views.verify_email, name='verify_email'),
    path('resend-otp/<int:user_id>/', views.resend_otp, name='resend_otp'),
]
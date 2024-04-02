// General
const uri_base = 'http://192.168.1.112:8000/';

// User authentication and uris
const tokenBoxName = 'USERTOKEN';
const userBoxName = 'USERBOX';
const primaryUserKey = 'FIRSTUSER';
const accessKey = 'access';
const refreshKey = 'refresh';
const uri_user_login = uri_base + 'users/auth/login/';
const uri_user_register = uri_base + 'users/auth/register/';
const uri_user = uri_base + 'users/auth/user/';
const uri_user_profile = uri_base + 'users/list-profiles/';
const uri_user_and_profile = uri_base + 'users/list-all/';
const uri_user_refresh_token = uri_base + 'users/auth/token/refresh/';

// Image handling uris
const imageAndUrlBoxName = 'IMAGEURLBOX';
const imageUrlKey = 'ALLIMAGEURLS';
const uri_default_images = uri_base + 'users/default-profile-images/';

// Tasks uris
const uri_tasks_list = uri_base + 'users/tasks/list-tasks/';
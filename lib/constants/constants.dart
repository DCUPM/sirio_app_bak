// General
const uriBase = 'http://192.168.1.112:8000/';
const authHeader = 'Authorization';
const authTokenType = 'Bearer';

// User authentication, boxes and uris
const tokenBoxName = 'USERTOKEN';
const userBoxName = 'USERBOX';
const primaryUserKey = 'FIRSTUSER';
const accessKey = 'access';
const refreshKey = 'refresh';
const uriUserLogin = '${uriBase}users/auth/login/';
const uriUserRegister = '${uriBase}users/auth/register/';
const uriUser = '${uriBase}users/auth/user/';
const uriUserProfile = '${uriBase}users/list-profiles/';
const uriUserAndProfile = '${uriBase}users/list-all/';
const uriUserRefreshToken = '${uriBase}users/auth/token/refresh/';

// Image handling box and uris
const imageAndUrlBoxName = 'IMAGEURLBOX';
const imageUrlKey = 'ALLIMAGEURLS';
const uriDefaultImages = '${uriBase}users/default-profile-images/';

// Tasks box and uris
const tasksBoxName = 'TASKSBOX';
const uriTasksList = '${uriBase}users/tasks/list-tasks/';

// Events box and uris
const eventsBoxName = 'EVENTSBOX';
const uriEventsList = '${uriBase}users/events/list-events/';
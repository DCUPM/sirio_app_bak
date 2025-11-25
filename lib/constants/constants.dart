// General
const uriBase = 'http://192.168.1.130:8000/';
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
const uriUserVerifyAdmin = '${uriBase}users/verify_admin/';
const uriUserVerifyStaff = '${uriBase}users/verify_staff/';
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
const uriTasksList = '${uriBase}users/tasks/list-tasks-events/';

// Objectives box and uris
const obectiveBoxName = 'OBJECTIVESBOX';
const uriObjectivesList = '${uriBase}users/objectives/';

// ObjectiveTask box and uris
const objectiveTaskBoxName = 'OBJECTIVTASKESBOX';
const uriObjectivesTasksList = '${uriBase}users/objectives-tasks/';

// Events box and uris
const eventsBoxName = 'EVENTSBOX';
const uriEventsList = '${uriBase}users/events/list-events/';

// CreationTask box and uris
const creationTaskBoxName = 'CREATIONTASKBOX';
const uriCreationTask = '${uriBase}users/tasks/normal/create/';

//CreationPuntualTask box and uris
const creationPuntualTaskBoxName = 'CREATIONPUNTUALTASKBOX';
const uriCreationPuntualTask = '${uriBase}users/tasks/punctual/create/';

//CreationEvent box and uris
const creationEventBoxName = 'CREATIONEVENTBOX';
const uriCreationEvent = '${uriBase}users/tasks/event/create/';

//ListUsers box and uris
const listUsersBoxName = 'LISTUSERSBOX';
const uriListUsers = '${uriBase}users/list-all/?tipo=0';

//ListProfile box and uris
const listProfileBoxName = 'LISTUSERSIDBOX';
const uriListProfile = 'users/list-profiles/?user_id=';

//AssignTaskToUser box and uris
const assignTaskToUserBoxName = 'ASSIGNTASKTOUSERBOX';
const uriAssignTaskToUser = '${uriBase}users/tasks/assign-user/';

//UnassignTaskToUser box and uris
const unassignTaskToUserBoxName = 'ASSIGNTASKTOUSERBOX';
const uriUnassignTaskToUser = '${uriBase}users/tasks/unassign-user/';

//AssignObjectiveToUser box and uris
const assignObjectiveToUserBoxName = 'ASSIGNOBJECTIVETOUSERBOX';
const uriAssignObjectiveToUser = '${uriBase}users/objectives/assign-objective-to-user/';

//UnassignObjectiveToUser box and uris
const unassignObjectiveToUserBoxName = 'UNASSIGNOBJECTIVETOUSERBOX';
const uriUnassignObjectiveToUser = '${uriBase}users/objectives/unassign-objective-to-user/';


// AddTaskToObjective box and uris
const addTaskToObjectiveBoxName = 'ADDTASKTOOBJECTIVEBOX';
const uriAddTaskToObjective = '${uriBase}users/objectives/add-task-to-objective/';

//RemoveTaskFromObjective box and uris
const removeTaskFromObjectiveBoxName = 'REMOVETASKFROMOBJECTIVEBOX';
const uriRemoveTaskFromObjective = '${uriBase}users/objectives/remove-task-from-objective/';

//ModifyNormalTask box and uris
const modifyNormalTaskBoxName = 'MODIFYPUNTUALTASKBOX';
const uriModifyNormalTask = '${uriBase}/users/tasks/normal/update/';

//ModifyPunctualTask box and uris
const modifyPuntualTaskBoxName = 'MODIFYPUNTUALTASKBOX';
const uriModifyPunctualTask = '${uriBase}users/tasks/punctual/update/';

//ModifyEvent box and uris
const modifyEventBoxName = 'MODIFYEVENTBOX';
const uriModifyEvent = '${uriBase}/users/tasks/event/update/';

//DeleteNormalTask box and uris
const deleteNormalTaskBoxName = 'DELETENORMALTASKBOX';
const uriDeleteNormalTask = '${uriBase}users/tasks/normal/delete/';

//DeletePuntualTask box and uris
const deletePuntualTaskBoxName = 'DELETEPUNTUALTASKBOX';
const uriDeletePuntualTask = '${uriBase}users/tasks/punctual/delete/';

//DeleteEvent box and uris
const deleteEventBoxName = 'DELETEEVENTBOX';
const uriDeleteEvent = '${uriBase}users/tasks/event/delete/';

//DeleteObjective box and uris
const deleteObjectiveBoxName = 'DELETEOBJECTIVEBOX';
const uriDeleteObjective = '${uriBase}users/objectives/delete/';

//CreateObjective box and uris
const createObjectiveBoxName = 'CREATEOBJECTIVEBOX';
const uriCreateObjective = '${uriBase}/users/objectives/create/';

//ModifyObjective box and uris
const modifyObjectiveBoxName = 'MODIFYOBJECTIVEBOX';
const uriModifyObjective = '${uriBase}/users/objectives/update/';

//FullUser box and uris
const fullUserBoxName = 'FULLUSERBOX';
const uriFullUser = '${uriBase}users/full/full-user/';

//RegisterUser box and uris
const registerUserBoxName = 'REGISTERUSERBOX';
const uriRegisterUser = '${uriBase}users/auth/wrap-register/';

//UpdateUser box and uris
const updateUserBoxName = 'UPDATEUSERBOX';
const uriUpdateUser = '${uriBase}users/auth/wrap-update/';

//DeleteUser box and uris
const deleteUserBoxName = 'DELETEUSERBOX';
const uriDeleteUser = '${uriBase}users/delete-user/';

//DeliverTask box and uris
const deliverTaskBoxName = 'DELIVERTASKBOX';
const uriDeliverTask = '${uriBase}users/tasks/deliver-task/';

//AssignTutor box and uris
const assignTutorBoxName = 'ASSIGNTUTORBOX';
const uriAssignTutor = '${uriBase}/users/assign-overseer/';

//CompleteTask box and uris
const completeTaskBoxName = 'COMPLETETASKBOX';
const uriCompleteTask = '${uriBase}users/tasks/complete-user-task/';

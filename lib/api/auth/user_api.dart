import 'dart:convert';
import 'package:flutter/foundation.dart';
import 'package:http/http.dart' as http;
import '../../constants/constants.dart' as cst;
//import '../../adapters//user_hive_adapter.dart';
import '../../api/hivebox/hive_box_api.dart';
import '../../api/image/image_api.dart';
/*import '../../api/tasks/normal_tasks_api.dart';
import '../../api/tasks/punctual_tasks_api.dart';
import '../tasks/events_api.dart';*/

Future<int> userLogin(String email, String password) async {
  int statusCode = -1;
  Map body =
  {
    "email": email,
    "password": password
  };
  var url = Uri.parse(cst.uriUserLogin);

  var res = await http.post(url, body: body);
  if (kDebugMode) {
    print(res.body);
    print(res.statusCode);
  }


  if (res.statusCode == 200) {
    Map json = jsonDecode(res.body);
    String accessToken = json[cst.accessKey];
    String refreshToken = json[cst.refreshKey];

    await putInBox(
        boxName: cst.tokenBoxName,
        key: cst.accessKey,
        value: accessToken
    );
    await putInBox(
        boxName: cst.tokenBoxName,
        key: cst.refreshKey,
        value: refreshToken
    );

    /*UserHive user = UserHive.fromJson(json);
    UserHive userWI = await downloadAndSaveUserProfilePicture(
         json['user']['profile']['profile_picture'], user, accessToken);

    await putInBox(
        boxName: cst.userBoxName,
        key: cst.primaryUserKey,
        value: userWI
    );

    // See inside box
    UserHive userX = await getFromBox(boxName: cst.userBoxName, key: cst.primaryUserKey);
    if (kDebugMode) {
      print(userX.profile.nombre);
    }*/

    // Deal with default images
    await downloadAndSaveImages(cst.uriDefaultImages, accessToken);
    /*await fetchAndSaveNormalTasks();
    await fetchAndSavePunctualTasks();
    await fetchAndSaveEvents();*/
  } /*else {
    throw http.ClientException('Error ${res.statusCode}: ${res.body}');
  }*/
  statusCode = res.statusCode;
  return statusCode;
}


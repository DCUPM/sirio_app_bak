import 'dart:convert';
import 'package:flutter/foundation.dart';
import 'package:http/http.dart' as http;

import '../../constants/constants.dart' as cst;
import '../hivebox/hive_box_api.dart' as hb_api;
import '../../adapters/tasks_hive_adapter.dart';

Future<void> fetchAndSaveTasks() async {
  final String accessToken = await hb_api.getFromBox(
      boxName: cst.tokenBoxName,
      key: cst.accessKey);

  if (accessToken.isEmpty) {
    throw Exception('Missing access token. Please login first.');
  }

  final url = Uri.parse(cst.uriTasksList);
  final response = await http.get(url, headers: {cst.authHeader: '${cst.authTokenType} $accessToken'});

  if (response.statusCode == 200) {
    final dynamic data = jsonDecode(response.body); // Decode the response body
    if (data is List && data.isNotEmpty) {
      // Assuming the list contains task objects and is not empty
      final List<dynamic> tasksJson = data;
      final List<TaskHive> tasks = tasksJson.map((taskJson) => TaskHive.fromJson(taskJson)).toList();
      for (TaskHive task in tasks) {
        await hb_api.putInBox(
            boxName: cst.tasksBoxName,
            key: task.id.toString(),
            value: task);
      }
    } else if (data.isEmpty) {
      if (kDebugMode) {
        print('No tasks found in the response.');
      }
    } else {
      throw Exception('Unexpected response format.');
    }
  } else {
    throw Exception('Failed to fetch tasks. Status code: ${response.statusCode}');
  }
}
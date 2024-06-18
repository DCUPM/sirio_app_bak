import 'dart:convert';
import 'package:flutter/foundation.dart';
import 'package:http/http.dart' as http;

import '../../constants/constants.dart' as cst;
import '../hivebox/hive_box_api.dart' as hb_api;
import '../../adapters/punctual_tasks_hive_adapter.dart';

Future<void> fetchAndSavePunctualTasks() async {
  final String accessToken = await hb_api.getFromBox(
    boxName: cst.tokenBoxName,
    key: cst.accessKey,
  );

  if (accessToken.isEmpty) {
    throw Exception('Missing access token. Please login first.');
  }

  final url = Uri.parse(cst.uriTasksList);
  final response = await http.get(url, headers: {cst.authHeader: '${cst.authTokenType} $accessToken'});

  if (response.statusCode == 200) {
    final dynamic data = jsonDecode(response.body);
    if (data is Map<String, dynamic> && data['punctual_tasks'] is List) {
      final List<dynamic> tasksJson = data['punctual_tasks'];
      final List<PunctualTaskHive> tasks = tasksJson.map((taskJson) => PunctualTaskHive.fromJson(taskJson)).toList();
      for (PunctualTaskHive task in tasks) {
        await hb_api.putInBox(
            boxName: cst.tasksBoxName,
            key: task.id.toString(),
            value: task);
      }
      if (kDebugMode) {
        print('Fetched and saved punctual tasks successfully.');
      }
    } else {
      throw Exception('Unexpected response format.');
    }
  } else {
    throw Exception('Failed to fetch tasks. Status code: ${response.statusCode}');
  }
}

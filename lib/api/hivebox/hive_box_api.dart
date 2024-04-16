import 'package:flutter/foundation.dart';
import 'package:hive/hive.dart';
import 'package:hive_flutter/hive_flutter.dart';

Future<void> putInBox({
  required String boxName,
  required String key,
  required dynamic value,
}) async {
  try {
    Box box = await Hive.openBox(boxName);
    if(!box.isOpen) {
      box = await Hive.openBox(boxName);
    }
    if(box.isOpen) {
      await box.put(key, value);
      box.close();
      if (kDebugMode) {
        print('Saved object to $boxName box with $key key correctly!');
      }
    }
  } catch (error) {
    throw HiveError('Hive error: ${error.toString()}');
  }
}

Future<dynamic> getFromBox({
  required String boxName,
  required String key,
}) async {
  try {
    Box box = await Hive.openBox(boxName);
    if(!box.isOpen) {
      box = await Hive.openBox(boxName);
    }
    if(box.isOpen) {
      var oReturn = await box.get(key);
      box.close();
      if(oReturn != null) {
        if (kDebugMode) {
          print('Retrieved object from $boxName box with $key key correctly!');
        }
        return oReturn;
      }
      else {
        throw Exception("In the box $boxName there was no $key. (return null)");
      }
    }
  } catch (error) {
    throw HiveError('Hive error: ${error.toString()}');
  }
}
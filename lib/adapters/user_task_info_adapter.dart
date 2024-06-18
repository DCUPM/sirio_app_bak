import 'package:hive/hive.dart';
part 'user_task_info_adapter.g.dart';

@HiveType(typeId: 9)
class UserTaskInfo extends HiveObject {
  @HiveField(0)
  DateTime assignmentDate;

  @HiveField(1)
  DateTime? completionDate;

  UserTaskInfo({
    required this.assignmentDate,
    this.completionDate,
  });

  factory UserTaskInfo.fromJson(Map<String, dynamic> json) {
    return UserTaskInfo(
      assignmentDate: DateTime.parse(json['assignment_date']),
      completionDate: json['completion_date'] != null
          ? DateTime.parse(json['completion_date'])
          : null,
    );
  }
}
import 'package:flutter/material.dart';
import 'package:hive/hive.dart';

import '../adapters/normal_tasks_hive_adapter.dart';
import '../api/hivebox/hive_box_api.dart';
import '../constants/constants.dart' as cst;

class XdVertareas extends StatefulWidget {
  @override
  _XdVertareasState createState() => _XdVertareasState();
}

class _XdVertareasState extends State<XdVertareas> {
  late Future<List<NormalTaskHive>> _tasksFuture;

  @override
  void initState() {
    super.initState();
    _tasksFuture = _loadTasks();
  }

  Future<List<NormalTaskHive>> _loadTasks() async {
    const boxName = cst.tasksBoxName;
    final box = await Hive.openBox(boxName);
    final tasks = <NormalTaskHive>[];
    for (var key in box.keys) {
      final task = await getFromBox(boxName: boxName, key: key);
      if (task != null) {
        tasks.add(task);
      }
    }
    await box.close();
    return tasks;
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text('Tareas'),
      ),
      body: FutureBuilder(
        future: _tasksFuture,
        builder: (context, snapshot) {
          if (snapshot.hasData) {
            final tasks = snapshot.data as List<NormalTaskHive>;
            return ListView.builder(
              itemCount: tasks.length,
              itemBuilder: (context, index) {
                return TaskListItem(
                  task: tasks[index],
                  onCheckboxChanged: (newValue) {
                    setState(() {
                      tasks[index].estado = newValue ? 3 : 1;
                      putInBox(boxName: cst.tasksBoxName, key: tasks[index].id.toString(), value: tasks[index]);
                    });
                  },
                  isChecked: tasks[index].estado == 3,
                );
              },
            );
          } else {
            return Center(child: CircularProgressIndicator());
          }
        },
      ),
    );
  }
}

class TaskListItem extends StatefulWidget {
  final NormalTaskHive task;
  final ValueChanged<bool> onCheckboxChanged;
  final bool isChecked;

  TaskListItem({
    required this.task,
    required this.onCheckboxChanged,
    required this.isChecked,
  });

  @override
  _TaskListItemState createState() => _TaskListItemState();
}

class _TaskListItemState extends State<TaskListItem> {
  late bool _isChecked;

  @override
  void initState() {
    super.initState();
    _isChecked = widget.isChecked;
  }

  @override
  Widget build(BuildContext context) {
    return ListTile(
      title: Text(
        widget.task.cabecera,
        style: TextStyle(
          fontFamily: 'Poppins',
          color: Color(0xff2d3f69),
        ),
      ),
      trailing: Checkbox(
        value: _isChecked,
        onChanged: (newValue) {
          widget.onCheckboxChanged(newValue ?? false);
          _isChecked = newValue ?? false;
          setState(() {});
        },
      ),
    );
  }
}
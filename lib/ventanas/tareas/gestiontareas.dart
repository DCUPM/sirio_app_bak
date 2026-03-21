// lib/gestiontareas.dart
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';
import '../../constants/constants.dart' as cst;
import '../../api/hivebox/hive_box_api.dart' as hb;
import 'eventos/modificarevento.dart';
import 'tareanormal/modificartareanormal.dart';
import 'tareapuntual/modificartareapuntual.dart';

class GestionTareas extends StatefulWidget {
  @override
  _GestionTareasState createState() => _GestionTareasState();
}

class _GestionTareasState extends State<GestionTareas> {
  List<dynamic> _normalTasks = [];
  List<dynamic> _punctualTasks = [];
  List<dynamic> _events = [];
  bool _isLoading = true;

  @override
  void initState() {
    super.initState();
    _fetchTasks();
  }

  Future<void> _fetchTasks() async {
    try {
      String token = await hb.getFromBox(
          boxName: cst.tokenBoxName, key: cst.accessKey);
      if (token.isEmpty) {
        throw Exception('Error: Missing access token.');
      }
      final url = Uri.parse('${cst.uriTasksList}?show_profile=true&expand_objective=true');
      final response = await http.get(
          url, headers: {cst.authHeader: '${cst.authTokenType} $token'});
      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        setState(() {
          _normalTasks = data['normal_tasks'];
          _punctualTasks = data['punctual_tasks'];
          _events = data['events'];
          _isLoading = false;
        });
      } else {
        throw Exception('Error: Failed to fetch tasks.');
      }
    } catch (e) {
      setState(() {
        _isLoading = false;
      });
      print(e);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(
          'Gestión de Tareas',
          style: TextStyle(
            fontFamily: 'Poppins',
            fontWeight: FontWeight.bold,
            color: Colors.white,
          ),
        ),
        centerTitle: true,
        backgroundColor: const Color(0xff2d3f69),
        iconTheme: IconThemeData(
          color: Colors.white, // Flecha de retroceso en blanco
        ),
      ),
      body: _isLoading
          ? Center(child: CircularProgressIndicator())
          : Padding(
        padding: const EdgeInsets.all(16.0),
        child: ListView(
          children: <Widget>[
            _buildExpansionTile('Tareas asociadas a objetivos', _normalTasks),
            _buildExpansionTile('Tareas puntuales', _punctualTasks),
            _buildExpansionTile('Eventos', _events),
          ],
        ),
      ),
    );
  }

  Widget _buildExpansionTile(String title, List<dynamic> tasks) {
    return ExpansionTile(
      title: Text(
        title,
        style: TextStyle(
          fontSize: 18,
          fontWeight: FontWeight.bold,
          fontFamily: 'Poppins',
          color: Color(0xff2d3f69),
        ),
      ),
      children: tasks.map((task) {
        return ListTile(
          title: Text(
            task['cabecera'],
            style: TextStyle(
              fontSize: 18,
              fontFamily: 'Poppins',
              color: Color(0xff2d3f69),
            ),
          ),
          trailing: Row(
            mainAxisSize: MainAxisSize.min,
            children: <Widget>[
              IconButton(
                icon: Icon(Icons.edit, color: Color(0xff2d3f69)),
                onPressed: () {
                  if (title == 'Tareas asociadas a objetivos') {
                    _navigateToModifyNormalTask(task);
                  } else if (title == 'Tareas puntuales') {
                    _navigateToModifyPunctualTask(task);
                  } else if (title == 'Eventos') {
                    _navigateToModifyEvent(task);
                  }
                },
              ),
              IconButton(
                icon: Icon(Icons.delete, color: Color(0xff2d3f69)),
                onPressed: () {
                  _showDeleteConfirmation(context, task, title);
                },
              ),
            ],
          ),
          onTap: () => _showTaskDetails(context, task, title),
        );
      }).toList(),
    );
  }

  void _showTaskDetails(BuildContext context, Map<String, dynamic> task, String category) {
    List<Widget> content = [];

    content.add(Wrap(
      children: [
        Text(
          'Descripción: ',
          style: TextStyle(
            fontFamily: 'Poppins',
            fontSize: 16,
            fontWeight: FontWeight.w400,
            color: Colors.black,
          ),
        ),
        Text(
          '${task['cuerpo']}',
          style: TextStyle(
            fontFamily: 'Poppins',
            fontSize: 16,
            fontWeight: FontWeight.w300,
            color: Colors.black,
          ),
        ),
      ],
    ));
    content.add(SizedBox(height: 10));

    if (category == 'Tareas asociadas a objetivos') {
      final objectiveName = task['objective'] != null ? task['objective']['nombre'] : 'Sin objetivo asignado';
      content.addAll([
        Wrap(
          children: [
            Text(
              'Objetivo: ',
              style: TextStyle(
                fontFamily: 'Poppins',
                fontSize: 16,
                fontWeight: FontWeight.w400,
                color: Colors.black,
              ),
            ),
            Text(
              '$objectiveName',
              style: TextStyle(
                fontFamily: 'Poppins',
                fontSize: 16,
                fontWeight: FontWeight.w300,
                color: Colors.black,
              ),
            ),
          ],
        ),
        SizedBox(height: 10),
        Wrap(
          children: [
            Text(
              'Periodicidad: ',
              style: TextStyle(
                fontFamily: 'Poppins',
                fontSize: 16,
                fontWeight: FontWeight.w400,
                color: Colors.black,
              ),
            ),
            Text(
              '${_getPeriodicidad(task['periodicidad'])}',
              style: TextStyle(
                fontFamily: 'Poppins',
                fontSize: 16,
                fontWeight: FontWeight.w300,
                color: Colors.black,
              ),
            ),
          ],
        ),
        SizedBox(height: 10),
        Wrap(
          children: [
            Text(
              'Puntos: ',
              style: TextStyle(
                fontFamily: 'Poppins',
                fontSize: 16,
                fontWeight: FontWeight.w400,
                color: Colors.black,
              ),
            ),
            Text(
              '${task['puntos']}',
              style: TextStyle(
                fontFamily: 'Poppins',
                fontSize: 16,
                fontWeight: FontWeight.w300,
                color: Colors.black,
              ),
            ),
          ],
        ),
      ]);
    } else if (category == 'Tareas puntuales') {
      content.addAll([
        Wrap(
          children: [
            Text(
              'Ubicación: ',
              style: TextStyle(
                fontFamily: 'Poppins',
                fontSize: 16,
                fontWeight: FontWeight.w400,
                color: Colors.black,
              ),
            ),
            Text(
              '${task['ubicacion']}',
              style: TextStyle(
                fontFamily: 'Poppins',
                fontSize: 16,
                fontWeight: FontWeight.w300,
                color: Colors.black,
              ),
            ),
          ],
        ),
        SizedBox(height: 10),
        Wrap(
          children: [
            Text(
              'Fecha de inicio: ',
              style: TextStyle(
                fontFamily: 'Poppins',
                fontSize: 16,
                fontWeight: FontWeight.w400,
                color: Colors.black,
              ),
            ),
            Text(
              '${task['fecha_inicio']}',
              style: TextStyle(
                fontFamily: 'Poppins',
                fontSize: 16,
                fontWeight: FontWeight.w300,
                color: Colors.black,
              ),
            ),
          ],
        ),
        SizedBox(height: 10),
        Wrap(
          children: [
            Text(
              'Fecha de fin: ',
              style: TextStyle(
                fontFamily: 'Poppins',
                fontSize: 16,
                fontWeight: FontWeight.w400,
                color: Colors.black,
              ),
            ),
            Text(
              '${task['fecha_fin']}',
              style: TextStyle(
                fontFamily: 'Poppins',
                fontSize: 16,
                fontWeight: FontWeight.w300,
                color: Colors.black,
              ),
            ),
          ],
        ),
        SizedBox(height: 10),
        Wrap(
          children: [
            Text(
              'Puntos: ',
              style: TextStyle(
                fontFamily: 'Poppins',
                fontSize: 16,
                fontWeight: FontWeight.w400,
                color: Colors.black,
              ),
            ),
            Text(
              '${task['puntos']}',
              style: TextStyle(
                fontFamily: 'Poppins',
                fontSize: 16,
                fontWeight: FontWeight.w300,
                color: Colors.black,
              ),
            ),
          ],
        ),
        SizedBox(height: 10),
        Text(
          'Alumnos:',
          style: TextStyle(
            fontFamily: 'Poppins',
            fontSize: 16,
            fontWeight: FontWeight.w400,
            color: Colors.black,
          ),
        ),
        SizedBox(height: 5),
        ..._buildUsersList(task['users']),
      ]);
    } else if (category == 'Eventos') {
      content.addAll([
        Wrap(
          children: [
            Text(
              'Ubicación: ',
              style: TextStyle(
                fontFamily: 'Poppins',
                fontSize: 16,
                fontWeight: FontWeight.w400,
                color: Colors.black,
              ),
            ),
            Text(
              '${task['ubicacion']}',
              style: TextStyle(
                fontFamily: 'Poppins',
                fontSize: 16,
                fontWeight: FontWeight.w300,
                color: Colors.black,
              ),
            ),
          ],
        ),
        SizedBox(height: 10),
        Wrap(
          children: [
            Text(
              'Límite de integrantes: ',
              style: TextStyle(
                fontFamily: 'Poppins',
                fontSize: 16,
                fontWeight: FontWeight.w400,
                color: Colors.black,
              ),
            ),
            Text(
              '${task['limite_integrantes']}',
              style: TextStyle(
                fontFamily: 'Poppins',
                fontSize: 16,
                fontWeight: FontWeight.w300,
                color: Colors.black,
              ),
            ),
          ],
        ),
        SizedBox(height: 10),
        Wrap(
          children: [
            Text(
              'Fecha de inicio: ',
              style: TextStyle(
                fontFamily: 'Poppins',
                fontSize: 16,
                fontWeight: FontWeight.w400,
                color: Colors.black,
              ),
            ),
            Text(
              '${task['fecha_inicio']}',
              style: TextStyle(
                fontFamily: 'Poppins',
                fontSize: 16,
                fontWeight: FontWeight.w300,
                color: Colors.black,
              ),
            ),
          ],
        ),
        SizedBox(height: 10),
        Wrap(
          children: [
            Text(
              'Fecha de fin: ',
              style: TextStyle(
                fontFamily: 'Poppins',
                fontSize: 16,
                fontWeight: FontWeight.w400,
                color: Colors.black,
              ),
            ),
            Text(
              '${task['fecha_fin']}',
              style: TextStyle(
                fontFamily: 'Poppins',
                fontSize: 16,
                fontWeight: FontWeight.w300,
                color: Colors.black,
              ),
            ),
          ],
        ),
        SizedBox(height: 10),
        Wrap(
          children: [
            Text(
              'Puntos: ',
              style: TextStyle(
                fontFamily: 'Poppins',
                fontSize: 16,
                fontWeight: FontWeight.w400,
                color: Colors.black,
              ),
            ),
            Text(
              '${task['puntos']}',
              style: TextStyle(
                fontFamily: 'Poppins',
                fontSize: 16,
                fontWeight: FontWeight.w300,
                color: Colors.black,
              ),
            ),
          ],
        ),
        SizedBox(height: 10),
        Text(
          'Alumnos:',
          style: TextStyle(
            fontFamily: 'Poppins',
            fontSize: 16,
            fontWeight: FontWeight.w400,
            color: Colors.black,
          ),
        ),
        SizedBox(height: 5),
        ..._buildUsersList(task['users']),
      ]);
    }

    showDialog(
      context: context,
      builder: (BuildContext context) {
        return AlertDialog(
          title: Center(
            child: FittedBox(
              fit: BoxFit.scaleDown,
              child: Text(
                task['cabecera'],
                style: TextStyle(
                  fontSize: 18,
                  fontWeight: FontWeight.bold,
                  fontFamily: 'Poppins',
                  color: Color(0xff2d3f69),
                ),
                maxLines: 1,
                overflow: TextOverflow.ellipsis,
              ),
            ),
          ),
          content: SingleChildScrollView(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: content,
            ),
          ),
          actions: [
            TextButton(
              onPressed: () {
                Navigator.of(context).pop();
              },
              child: Text(
                'Cerrar',
                style: TextStyle(fontFamily: 'Poppins'),
              ),
            ),
          ],
        );
      },
    );
  }

  List<Widget> _buildUsersList(Map<String, dynamic> users) {
    if (users.isEmpty) {
      return [
        Text(
          'No hay alumnos asignados.',
            style: TextStyle(
              fontFamily: 'Poppins',
              fontSize: 16,
              fontWeight: FontWeight.w300,
              color: Colors.black,
            ),
        ),
      ];
    }

    return users.values.map((user) {
      final profile = user['profile'];
      final nombreCompleto = '${profile['nombre']} ${profile['apellidos']}';
      return Text(
        '- $nombreCompleto',
        style: TextStyle(
          fontFamily: 'Poppins',
          fontSize: 16,
          fontWeight: FontWeight.w300,
          color: Colors.black,
        ),
      );
    }).toList();
  }

  String _getPeriodicidad(int periodicidad) {
    switch (periodicidad) {
      case 0:
        return 'Diaria';
      case 1:
        return 'Semanal';
      case 2:
        return 'Mensual';
      case 3:
        return 'Anual';
      default:
        return 'Desconocida';
    }
  }

  void _showDeleteConfirmation(BuildContext context, Map<String, dynamic> task, String category) {
    String taskType;
    String deleteUri;

    if (category == 'Tareas asociadas a objetivos') {
      taskType = 'tarea asociada a un objetivo';
      deleteUri = '${cst.uriDeleteNormalTask}${task['id']}/';
    } else if (category == 'Tareas puntuales') {
      taskType = 'tarea puntual';
      deleteUri = '${cst.uriDeletePuntualTask}${task['id']}/';
    } else {
      taskType = 'evento';
      deleteUri = '${cst.uriDeleteEvent}${task['id']}/';
    }

    // elegir artículo correcto: 'el' para evento, 'la' para tareas
    final articleLower = (category == 'Eventos') ? 'el' : 'la';
    final article = articleLower; // nombre histórico usado en el resto del código

    showDialog(
      context: context,
      builder: (BuildContext context) {
        return AlertDialog(
          title: Text(
            'Confirmación de eliminación',
            style: TextStyle(
              fontSize: 18,
              fontWeight: FontWeight.bold,
              fontFamily: 'Poppins',
              color: Color(0xff2d3f69),
            ),
          ),
          content: Text(
            '¿Estás seguro de que quieres eliminar $article $taskType "${task['cabecera']}"?',
            textAlign: TextAlign.center,
            style: TextStyle(
              fontFamily: 'Poppins',
              fontSize: 16,
              fontWeight: FontWeight.w300,
              color: Colors.black,
            ),
          ),
          actions: [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                TextButton(
                  onPressed: () async {
                    // Cerrar el diálogo de confirmación antes de realizar la petición
                    Navigator.of(context).pop();
                    final success = await _deleteTask(deleteUri);
                    if (success) {
                      // en el popup de éxito usamos la capitalización inicial
                      _showDeletionSuccess(article, taskType, task['cabecera']);
                    } else {
                      // mostrar mensaje de error usando artículo en minúscula (en medio de la frase)
                      _showError('Error al eliminar $articleLower $taskType "${task['cabecera']}".');
                    }
                  },
                  style: TextButton.styleFrom(
                    backgroundColor: const Color(0xff2d3f69),
                    foregroundColor: Colors.white,
                  ),
                  child: Text('Eliminar'),
                ),
                TextButton(
                  onPressed: () {
                    Navigator.of(context).pop();
                  },
                  child: Text('Cancelar'),
                ),
              ],
            ),
          ],
        );
      },
    );
  }

  Future<bool> _deleteTask(String uri) async {
    try {
      String token = await hb.getFromBox(
          boxName: cst.tokenBoxName, key: cst.accessKey);
      if (token.isEmpty) {
        throw Exception('Error: Missing access token.');
      }
      final response = await http.delete(
          Uri.parse(uri), headers: {cst.authHeader: '${cst.authTokenType} $token'});
      if (response.statusCode == 204) {
        _fetchTasks();
        return true;
      } else {
        print('Delete failed: ${response.statusCode} ${response.body}');
        return false;
      }
    } catch (e) {
      print(e);
      return false;
    }
  }

  void _showDeletionSuccess(String article, String taskType, String cabecera) {
    showDialog(
      context: context,
      builder: (BuildContext context) {
        return AlertDialog(
          title: Text(
            'Éxito',
            textAlign: TextAlign.center,
            style: TextStyle(
              fontFamily: 'Poppins',
              fontSize: 20,
              fontWeight: FontWeight.bold,
              color: Color(0xff2d3f69),
            ),
          ),
          content: Text(
            '${article[0].toUpperCase() + article.substring(1)} $taskType "$cabecera" se ha eliminado correctamente.',
            textAlign: TextAlign.center,
            style: TextStyle(
              fontFamily: 'Poppins',
              fontSize: 16,
              fontWeight: FontWeight.w300,
              color: Colors.black,
            ),
          ),
          actions: [
            TextButton(
              onPressed: () {
                Navigator.of(context).pop();
              },
              child: Text('Aceptar'),
            ),
          ],
        );
      },
    );
  }

  void _showError(String mensaje) {
    showDialog(
      context: context,
      builder: (BuildContext context) {
        return AlertDialog(
          title: Text(
            'Error',
            style: TextStyle(
              fontSize: 18,
              fontWeight: FontWeight.bold,
              fontFamily: 'Poppins',
              color: Colors.red,
            ),
          ),
          content: Text(mensaje),
          actions: [
            TextButton(
              onPressed: () {
                Navigator.of(context).pop();
              },
              child: Text('Aceptar'),
            ),
          ],
        );
      },
    );
  }

  Future<void> _navigateToModifyNormalTask(Map<String, dynamic> task) async {
    final result = await Navigator.push(
      context,
      MaterialPageRoute(
        builder: (context) => ModificarTareaNormal(task: task),
      ),
    );

    if (result == true) {
      _fetchTasks();
    }
  }

  Future<void> _navigateToModifyPunctualTask(Map<String, dynamic> task) async {
    final result = await Navigator.push(
      context,
      MaterialPageRoute(
        builder: (context) => ModificarTareaPuntual(task: task),
      ),
    );

    if (result == true) {
      _fetchTasks();
    }
  }

  Future<void> _navigateToModifyEvent(Map<String, dynamic> task) async {
    final result = await Navigator.push(
      context,
      MaterialPageRoute(
        builder: (context) => ModificarTareaEvento(task: task),
      ),
    );

    if (result == true) {
      _fetchTasks();
    }
  }
}
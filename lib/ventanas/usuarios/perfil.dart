import 'package:flutter/material.dart';
import 'dart:convert';
import 'package:http/http.dart' as http;
import 'package:prueba_adobe/ventanas/usuarios/modificarperfilalumno.dart';
import '../../constants/constants.dart' as cst;
import '../../api/hivebox/hive_box_api.dart' as hb;
import 'package:intl/intl.dart';

import '../xd_inicio.dart';
import 'modificarperfilprofesor.dart';
import 'modificarusuario.dart';


class ProfileScreen extends StatefulWidget {
  @override
  _ProfileScreenState createState() => _ProfileScreenState();
}

class _ProfileScreenState extends State<ProfileScreen> {
  Map<String, dynamic>? userData;
  bool isLoading = true;

  @override
  void initState() {
    super.initState();
    fetchUserData();
  }

  Future<void> fetchUserData() async {
    try {
      final response = await http.get(
        Uri.parse(cst.uriUser),
        headers: {cst.authHeader: '${cst.authTokenType} ${await _getToken()}'},
      );

      if (response.statusCode == 200) {
        setState(() {
          userData = json.decode(response.body);
          isLoading = false;
        });
      } else {
        throw Exception('Error al cargar los datos del usuario');
      }
    } catch (e) {
      print(e);
      setState(() {
        isLoading = false;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(
          'Perfil',
          style: TextStyle(
            fontFamily: 'Poppins',
            fontWeight: FontWeight.bold,
            color: Colors.white,
          ),
        ),
        centerTitle: true,
        backgroundColor: const Color(0xff2d3f69),
        iconTheme: IconThemeData(
          color: Colors.white,
        ),
        actions: [
          IconButton(
            icon: Icon(Icons.edit, color: Colors.white),
            onPressed: () async {
              bool? result;
              if (userData!['profile']['tipo'] == 0) {
                // Redirigir a modificarperfilalumno.dart
                result = await Navigator.push(
                  context,
                  MaterialPageRoute(
                    builder: (context) => ModificarAlumno(
                      user: userData!,
                    ),
                  ),
                );
              } else if (userData!['profile']['tipo'] == 1) {
                // Redirigir a modificarperfilprofesor.dart
                result = await Navigator.push(
                  context,
                  MaterialPageRoute(
                    builder: (context) => ModificarProfesor(
                      user: userData!,
                    ),
                  ),
                );
              }
              if (result == true) {
                // Refrescar los datos del usuario
                fetchUserData();
              }
            },
          ),
        ],
      ),
      body: isLoading
          ? Center(child: CircularProgressIndicator())
          : userData == null
          ? Center(child: Text('Error al cargar los datos'))
          : Padding(
        padding: EdgeInsets.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: <Widget>[
            SizedBox(height: 20),
            Text(
              userData!['profile']['nombre'] ?? 'Dato Nombre',
              style: TextStyle(
                color: Color(0xff2d3f69),
                fontSize: 35,
                fontFamily: 'Poppins',
              ),
            ),
            SizedBox(height: 5),
            Text(
              userData!['profile']['apellidos'] ?? 'Dato Apellido',
              style: TextStyle(
                fontSize: 16,
                fontFamily: 'Poppins',
              ),
            ),
            SizedBox(height: 5),
            Text(
              userData!['profile']['dni_nie_pasaporte'] ?? 'Dato DNI',
              style: TextStyle(
                fontSize: 16,
                fontFamily: 'Poppins',
              ),
            ),
            SizedBox(height: 15),
            Container(
              decoration: BoxDecoration(
                color: Color(0xffededed),
                borderRadius: BorderRadius.circular(5),
              ),
              padding: EdgeInsets.symmetric(horizontal: 10, vertical: 5),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  SizedBox(height: 10),
                  Row(
                    children: [
                      Icon(Icons.calendar_today, size: 20, color: Colors.black),
                      SizedBox(width: 10),
                      Text(
                        formatFecha(userData!['profile']['fecha_nacimiento'] ?? 'Dato Fecha'),
                        style: TextStyle(
                          fontSize: 16,
                          fontFamily: 'PoppinsLight',
                          color: Colors.black,
                        ),
                      ),
                    ],
                  ),
                  SizedBox(height: 15),
                  Row(
                    children: [
                      Icon(Icons.location_on, size: 20, color: Colors.black),
                      SizedBox(width: 10),
                      Text(
                        formatHogar(userData!['profile']['hogar']),
                        style: TextStyle(
                          fontSize: 16,
                          fontFamily: 'PoppinsLight',
                          color: Colors.black,
                        ),
                      ),
                    ],
                  ),
                  SizedBox(height: 15),
                  Row(
                    children: [
                      Icon(Icons.person, size: 20, color: Colors.black),
                      SizedBox(width: 10),
                      Text(
                        userData!['profile']['tipo'] == 0
                            ? 'Alumno'
                            : 'Profesor',
                        style: TextStyle(
                          fontSize: 16,
                          fontFamily: 'PoppinsLight',
                          color: Colors.black,
                        ),
                      ),
                    ],
                  ),
                  SizedBox(height: 15),
                  Row(
                    children: [
                      Icon(Icons.email, size: 20, color: Colors.black),
                      SizedBox(width: 10),
                      Text(
                        userData!['email'] ?? 'Dato Email',
                        style: TextStyle(
                          fontSize: 16,
                          fontFamily: 'PoppinsLight',
                          color: Colors.black,
                        ),
                      ),
                    ],
                  ),
                  SizedBox(height: 10),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
  Future<String> _getToken() async {
    String token = await hb.getFromBox(
        boxName: cst.tokenBoxName, key: cst.accessKey);
    if (token.isEmpty) {
      throw Exception('Error: Missing access token.');
    }
    return token;
  }

  String formatFecha(String fecha) {
    try {
      final parsedDate = DateTime.parse(fecha);
      return DateFormat('dd-MM-yyyy').format(parsedDate);
    } catch (e) {
      return 'Fecha inválida';
    }
  }

  // Devuelve texto formateado para el campo "hogar".
  // Si el valor es 0 devuelve "'Pili Bergé'", si es 1 devuelve "'Mechu Herrero",
  // si es nulo devuelve 'Dato Hogar', en otro caso devuelve la representación en cadena.
  String formatHogar(dynamic hogar) {
    if (hogar == null) return 'Dato Hogar';
    final s = hogar.toString();
    if (s == '0') return 'Pili Bergé';
    if (s == '1') return 'Mechu Herrero';
    return s;
  }
}
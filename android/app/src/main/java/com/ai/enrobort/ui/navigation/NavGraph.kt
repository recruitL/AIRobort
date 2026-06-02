package com.ai.enrobort.ui.navigation

import androidx.compose.foundation.layout.padding
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.Settings
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.navigation.NavType
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import androidx.navigation.navArgument
import com.ai.enrobort.ui.FreeTalkScreen
import com.ai.enrobort.ui.HomeScreen
import com.ai.enrobort.ui.ScriptInputScreen
import com.ai.enrobort.ui.ScriptPracticeScreen
import com.ai.enrobort.ui.SettingsScreen

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun EnRobortNavHost() {
    val navController = rememberNavController()

    NavHost(
        navController = navController,
        startDestination = Routes.HOME,
    ) {
        composable(Routes.HOME) {
            Scaffold(
                topBar = {
                    TopAppBar(
                        title = { Text("English Speaking Coach") },
                        actions = {
                            IconButton(onClick = { navController.navigate(Routes.SETTINGS) }) {
                                Icon(
                                    imageVector = Icons.Default.Settings,
                                    contentDescription = "Settings",
                                )
                            }
                        },
                    )
                },
            ) { innerPadding ->
                HomeScreen(
                    modifier = Modifier.padding(innerPadding),
                    onScriptPracticeClick = { navController.navigate(Routes.SCRIPT_INPUT) },
                    onFreeTalkClick = { navController.navigate(Routes.FREE_TALK) },
                )
            }
        }

        composable(Routes.SCRIPT_INPUT) {
            ScreenScaffold(
                title = "Script Practice",
                onBack = { navController.popBackStack() },
            ) { innerPadding ->
                ScriptInputScreen(
                    modifier = Modifier.padding(innerPadding),
                    onStartPracticeClick = { sessionId ->
                        navController.navigate("${Routes.SCRIPT_PRACTICE}/$sessionId")
                    },
                )
            }
        }

        composable(
            route = "${Routes.SCRIPT_PRACTICE}/{sessionId}",
            arguments = listOf(navArgument("sessionId") { type = NavType.StringType }),
        ) { backStackEntry ->
            val sessionId = backStackEntry.arguments?.getString("sessionId").orEmpty()
            ScreenScaffold(
                title = "Practice",
                onBack = { navController.popBackStack() },
            ) { innerPadding ->
                ScriptPracticeScreen(
                    modifier = Modifier.padding(innerPadding),
                    sessionId = sessionId,
                    onNavigateHome = {
                        navController.navigate(Routes.HOME) {
                            popUpTo(Routes.HOME) { inclusive = true }
                            launchSingleTop = true
                        }
                    },
                    onNavigateScriptInput = {
                        navController.navigate(Routes.SCRIPT_INPUT) {
                            popUpTo(Routes.HOME) { inclusive = false }
                            launchSingleTop = true
                        }
                    },
                )
            }
        }

        composable(Routes.FREE_TALK) {
            ScreenScaffold(
                title = "Free Talk",
                onBack = { navController.popBackStack() },
            ) { innerPadding ->
                FreeTalkScreen(modifier = Modifier.padding(innerPadding))
            }
        }

        composable(Routes.SETTINGS) {
            ScreenScaffold(
                title = "Settings",
                onBack = { navController.popBackStack() },
            ) { innerPadding ->
                SettingsScreen(modifier = Modifier.padding(innerPadding))
            }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun ScreenScaffold(
    title: String,
    onBack: () -> Unit,
    content: @Composable (innerPadding: androidx.compose.foundation.layout.PaddingValues) -> Unit,
) {
    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text(title) },
                navigationIcon = {
                    IconButton(onClick = onBack) {
                        Icon(
                            imageVector = Icons.AutoMirrored.Filled.ArrowBack,
                            contentDescription = "Back",
                        )
                    }
                },
            )
        },
        content = content,
    )
}
